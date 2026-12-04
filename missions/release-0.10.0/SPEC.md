---
id: OPR.0.10.0
mission: release-0.10.0
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope mission create)"
created: "2026-12-03"
intent: "eta v0.10.0: openconf (MIT, pinned 0.0.21, Python 3.12+) becomes the default conformer search for minima (openconf only, recorded ETKDG fallback for organic inputs) and TS ensembles (frozen-pose samples only); frozen atoms become a project concept; metal species become plannable through graph-identity species with per-ligand bond orders; every record states its sampler; Tiers 1-5 rerun with a reported proline_N check, openconf's Cu TS re-located and relaxed into a Cu minimum, a tutorial and Phase 3 deltas for TJ; and an opt-in, cached CREST 3.0.2 TS sampler (sampler: crest) rerun on Tier 5 and the Cu TS on UMA beside openconf (replan 6)."
depends_on: []
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: compiled
node_id: null
lore_refs: [ADR-0001, ADR-0010, ADR-0013, ADR-0014, ADR-0016, ADR-0019, ADR-0021, ADR-0022, ADR-0025, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0038, ADR-0041, ADR-0042, ADR-0043, ADR-0044, ADR-0045, ADR-0047, ADR-0049, ADR-0050]
hacf_source: {draft: spec/active/Draft_PRD.md}
---

# SuperPRD: eta v0.10.0 — openconf as the Default Conformer Search, Frozen Atoms, Metal Species

## Intent

eta v0.10.0: openconf (MIT, pinned 0.0.21, Python 3.12+) becomes eta's default conformer search, for
minima (openconf only, with a recorded automatic ETKDG fallback for organic species when openconf
fails) and for TS ensembles (openconf's frozen-pose search only). Frozen
atoms become a project concept (TS active atoms plus atoms that control selectivity or product
outcome). Metal species become plannable through graph-identity species (GW-1), fed to openconf with
per-ligand bond orders. Every record states which sampler ran. Tiers 1–5 rerun on the new default,
with a reported proline_N check, openconf's own Cu TS re-located on eta's engines and relaxed downhill
into a computed Cu minimum, a tutorial, and Phase 3 deltas for TJ on a page.

**Base.** origin/main `2f7b09c` (the v0.9.0 release), branch `feature/eta-rxncat-v0.10.0`. Every
code fact below was re-read at `2f7b09c` by resolve (2026-12-03); a slice that finds a cited line
moved re-derives it from the file and says so in its proof. Version 0.9.0 → 0.10.0. v0.10.1 stays
paused (built, unpushed) and is rebased onto this release after its verdict (§5 Conflicts).

**Inputs (sha256 checked by resolve before compile, all match):**
- Draft_PRD rev 1 `e8a50a6e…42e4` (architect). Rev 0 `fed866d1…a4ea` is superseded and not used.
- RedTeam_Report rev 0 `a8c10459…4992` (0C/6H/8M/7L + M-9) and rev 1 delta `0fb950ea…a6` (1C/4H/9M/4L).
  The rev 1 verdict table (its §1) says which rev 0 items stay open; both are mediated below.
- CONFLICTS_rev1 `5f44a683…4445`; licence-verification (architect, openconf 0.0.21).
The Draft and both reports are archived by this compile; their scrubbed design export is slice 07's.

**Lore.** `hyper_lore.py list --json` (2026-12-03): 77 nodes (49 CANON, 22 PROPOSED, 5 SUPERSEDED,
1 RETIRED). CANON binds; PROPOSED is context. `lore_refs` lists the CANON nodes this mission leans on.
This mission **proposes** changes to three CANON nodes and never edits them: ADR-0025 (superseded in
its two-pass-on-the-default-path sentence, TJ Q-N2 B), ADR-0043 (amended: openconf is the TS
default), ADR-0041 (its "omit at default" exception widened to the sampler keys). ADR-0032's "core"
becomes the frozen atoms (amended). ADR-0050 is **not** amended: openconf faults never join its
allow-list (T7). Seats propose; TJ approves with `/hyper-lore-approve`.

**Replan 6, the CREST amendment (resolve, 2026-12-04).** TJ placed CREST in this release ("Into
v0.10.0 now"). Inputs, sha256 checked before compile, both match the lead's brief:
- Draft_PRD (the architect, 2026-12-04) `15ae5ac04d6414589bce8f9a096adef376e1f443cb57d7fe01ca999dc129c07e`;
- RedTeam_Report (3 High / 9 Medium / 11 Low) `750c1fa2b62e179eb991e230bd8dd786a3bbb85a3a1c6ab8854616ea5fe01f2e`.

Both are archived by this replan (paths in NOTES). The replan adds slices 10–12 (R24–R32, T22–T33,
PM13–PM15) and widens slice 07 (R33–R34). Slice 06 gains one sentence (slice 12 appends to its
Phase 3 row). Slices 01–05, 08 and 09 are untouched. The lore read had 86 nodes. CREST's design
**amends no CANON node**: ADR-0016 (runtime knobs unkeyed) and ADR-0022 (one engine tag per model
family) hold as written, because T24 keeps threads, timeout and memory cap out of the key and keys
the search under the TS engine's own stage (H-3, below). It proposes ADR-0087 and ADR-0088 (lore
items 10–11). The red team's own process slip (an in-place edit of its own report before hand-off)
is noted and is not a finding about the Draft.

**Replan 7, the TS topology row (resolve, 2026-12-04).** Spec-only, from the lead's brief carrying TJ's
ruling (row Topology-R7 below); no Draft or red-team input. Slice 06 found t3.gfn2 and t4.gfn2 going
pass → fail on `ts_topology_records_allowed_forming` alone, because openconf gave TS1a_n no sample
beyond its seed on GFN2, so no `ts_sample` audit exists for it (R16's "finding for TJ"). The replan adds
slice 13 (R35, T34, G11), built offline after slice 06 and before slice 10. It also adds 13 to slice
12's dependencies, because slice 12 copies 13's acceptance root. No slice 06 file is edited, and no
lore is proposed (ADR-0074 keeps TS audits record-only; the row is a harness acceptance row).

### TJ decisions (verbatim; binding)

| Id | Source | Text (verbatim) | Effect |
|---|---|---|---|
| Ask | `<queue-item>` | "I want to try out this confirmational search, and I want to make sure that it gets into ETA's v0.10.0. … Check its licensing and everything to ensure that it can be used seems to cover both organic and transition metal complexes" | The release |
| Placement | `<queue-item>` | "I'd actually like to delay v0.10.1 and add this to v0.10.0 as its own release. Pause v0.10.1 …" | Own release, v0.10.1 paused |
| Q-O1 | `<queue-item>` | "A: Core dep, py≥3.12 (Rec)" | R1 |
| Q-O2 | `<queue-item>` | "B: Default now" | openconf default; Tier 1–5 reruns; every changed fixture a Phase 3 delta on a page |
| Q-O3 | `<queue-item>` | "B: Pull metal work in" | GW-1 + both large-complex carries move here; GW-2 stays v0.10.4 (TJ Q-U1 A, 12-01) |
| Q-O4 | `<queue-item>` | "B: openconf's Cu TS" | R14: a reproducibility example, not a literature comparison |
| Q-O5 | `<queue-item>` | "A: Core + face closure", and: "Just because an atom is not part of the transition state bond forming or breaking process. If it controls the facial selectivity, it should be part of the frozen atoms in a transition state search, confirmational search, etc. So we need to define the meaning of frozen atoms to not only include the transition state active atoms, but also atoms that control selectivity or any kind of product outcome" | R2–R3; lore proposal quoting TJ |
| Q-O6 | `<queue-item>` | "C: Drop if openconf works" | R17 decides pinned-bounds |
| Q-N2 | `<queue-item>` | "B: openconf only" — "Please record that as a Known issue and in the CHANGELOG's Breaking section." | R5: openconf-only minima default; s-cis loss is Breaking (narrowed by Q-T1b A to dienes the supplement does not cover); ADR-0025 supersede **proposed** |
| Q-R1 | `<queue-item>` | "B: Relax the Cu TS" — relax the re-located Cu TS downhill on UMA into a computed minimum; provenance "derived from openconf's Rowan example, with no paper behind it" | R14b: deterministic recipe (T9); a Phase 3 item |
| Q-R2 | `<queue-item>` | "Fallback tip ETKDG for organic molecules now and in the future fall back to crest for all molecules" | R10b: automatic, recorded ETKDG fallback for organic inputs when openconf fails; metal inputs fail clearly; CREST on the README roadmap as its own later release (external subprocess, LGPL) |
| Q-P4 | `<queue-item>` (replan, 2026-12-03) | After PM4a stopped (1 imaginary mode, 0 forming pairs at ±0.05 Å): "I think it's a combination of A and C. … let's go with option a but moving forward, we should start building out this combination that I've just described as a new option C" | T15: the Cu TS forming bonds are named from the chemistry and checked against the UMA mode (R14, R14b); option C is v0.11.0 (Q-C1) |
| Q-C1…Q-C8 | `<queue-item>` (replan, 2026-12-03) | Q-C1 "A: v0.11.0, before CREST (Rec)"; Q-C2 "A: One reaction step (Rec)"; Q-C3 "A: Yours wins (Rec)"; Q-C4 "A: Global gate stays (Rec)"; Q-C5 "A: Page buttons + CLI (Rec)"; Q-C6 "A: Envelope from verdicts (Rec)"; Q-C7 "A: Flagged + 5% sample (Rec)"; Q-C8 "A: Start now (Rec)" | Option C (TS validation with human verdicts) is v0.11.0 and CREST moves to v0.12.0 (R21); only Q-C8 reaches this mission: T16, the TS confirm/reject table (R13b, R18). v0.10.0 scope is otherwise unchanged |
| Q-C9…Q-C12 | `<queue-item>` (replan 2, 2026-12-03) | Q-C9 "A: Re-look at s4 (Rec)" (TJ re-judged O_13 s4 **bad**, `tj_verdicts_v2.json`); **Q-C10 "B: Fix now in v0.10.x"**: "heavy-atom bonds must match and each heavy atom must keep the same number of H's, but H labels may swap"; Q-C11 "B: Advisory until v1.2"; Q-C12 "B: A + 3 paper seeds" | Q-C10 B → slice 08, the H-relabel identity rule (R22, T20, PM11), built after slice 03 and before 04–06 (lead placement), with a PROPOSED ADR amending ADR-0074 (lore item 8). Q-C9, Q-C11 and Q-C12 are v0.11.0 inputs or review-page work, outside this mission |
| Q-HC1 | `<queue-item>` (replan 5, 2026-12-04, via the advisor) | "H–C window 1.2–1.9 Å (Recommended)". Conditions: it applies to every forming H–C bond, not only Cu; check it against TJ's 83 good TSs before pinning, with outliers to TJ on a page and none accepted silently; then rerun the Cu TS on UMA and the Cu minimum (Q-R1 B, R14b) | Slice 09 (R23, R23b, T21, PM12), built after 05 and before 06, with PROPOSED ADR-0086 amending ADR-0077 (lore item 9). PM12 found no outlier. Slice 05's requirements 2 (UMA) and 3 move to slice 09 by the lead's ruling |
| Placement-CREST | `<queue-item>` (replan 6, 2026-12-04 01:20Z) | "Into v0.10.0 now" (option B) | Slices 10–12 and the widened 07; §3 Out loses "CREST (v0.12.0)" |
| CREST Q1 | `<queue-item>` (replan 6, 2026-12-04) | "A": opt-in keyed TS sampler `sampler: crest`; openconf stays the default; CREST vs openconf side by side on his page | R24, R27; T7's fallback chain unchanged |
| CREST Q2 | `<queue-item>` (replan 6, 2026-12-04) | "A": keep the Q-O5 frozen core; ONE extra UMA TS search from the loose-pucker proline_N start, a REPORTED diagnostic only | R31; ADR-0078 unchanged |
| CREST Q3 | `<queue-item>` (replan 6, 2026-12-04) | "A": CREST reruns are the Cu TS on UMA + Tier 5 on UMA (proline_N, dma_O, dma_N, dma_N14) + the loose-pucker test; no GFN2 CREST reruns | R30, R31; slice 06 unchanged |
| CREST Q4 | `<queue-item>` (replan 6, 2026-12-04) | "A": GFN-FF default; GFN2-xTB as the keyed option `crest_method: gfn2` | R24 |
| CREST Q5 | `<queue-item>` (replan 6, 2026-12-04) | "A": accept the CREST v3.0.2 GNU static binary as for xtb (ADR-0021): user-downloaded, subprocess + file I/O, never vendored, sha256-pinned, one licence-inventory row | R25, lore item 10 |
| CREST Q6 | `<queue-item>` (replan 6, 2026-12-04) | "A": DROP pinned-bounds, as a v0.10.0 comparator and from the v0.10.2 slot | R17's "not handled" branch closed; R33; §5 Conflicts |
| Cu page | `<queue-item>` (replan 6, 2026-12-04) | TJ, on CREST Q1: the Cu TS review page comes ONCE, after the slice 09 rerun; no page for the failed saddle | Built by the advisor, not here. Slice 12's Cu CREST block goes on the Phase 3 page (R32) |
| Topology-R7 | `<queue-item>` (replan 7, 2026-12-04, via the advisor) | "Check existing, report empties (Recommended)": the row passes when every EXISTING `ts_sample` topology record allows exactly the forming bonds AND at least one such record exists in the run; a TS node with no samples is REPORTED BY NAME, not failed (e.g. "TS1a_n: seed only, no sample record"); built and audited before the Phase 3 page, which shows the seed-only TSs | Slice 13 (R35, T34); R16 and R18 notes |
| Standing | standing | Core licence MIT/BSD; PRDs read-only; Phase 3 on a page (the advisor builds it); cite every paper with verified DOIs (ΔG → Grimme 2012); no PDFs; clean room; scrub gate; host-queue heavy rule | SR-1…SR-7 |

### TJ's answers to the red team's rev 1 questions (verbatim where quoted; binding)

| Id | Question | TJ's answer | Effect |
|---|---|---|---|
| Q-T1 | Tier 1 under openconf-only minima: its "both diene classes" gate fails (red team H-A) | **B:** Tier 1 runs openconf only and its s-cis assertion is dropped for now; the gap is a Known issue. TJ: "Drop the s-cis check for now, but understand that this is likely just a very high energy comforter, and you may potentially find it if you increase the energy window of openconf" | Tier 1 runs openconf only (kept). The dropped check is **superseded by Q-T1b A** below. Resolve's measurement **PM10** (below) tested TJ's window hypothesis |
| Q-T1b | After PM10: restore s-cis through a keyed diene torsion supplement? | **A:** "A: Restore via supplement (Rec)" | R5a (T14): `openconf_torsion_supplement: diene_v1` by default, through openconf's public `torsion_library=`; recorded in every result; Tier 1's full class gate (s-cis **and** s-trans) **restored** on the openconf default; the s-cis Known issue narrows to dienes the supplement does not cover; an upstream openconf issue is a polish item for TJ, not now |
| Q-T2 | openconf TS samples are 1–2 per Tier TS template (red team H-B) | **B:** openconf samples only; no `n_perturb` beside them. Ensembles shrink to 1–5 per template; every TS ensemble and Boltzmann-weighted selectivity change goes to TJ on the page | R7, T5 |
| Q-T3 | Descope order before the 12-06T02:00Z reset | **B:** no descoping; v0.10.0 ships complete, even after the reset. Keep the 60% weekly ceiling and the host FIFO rules; if the meter forces a pause, pause at a slice boundary and report | No descope order; SR-2 pause rule |

**PM10 (resolve, 2026-12-03; Q-T1 B's measurement).** CPU only, scratch venv (openconf 0.0.21,
rdkit 2026.9.2, numpy 2.5.5), `random_seed` 42, one thread, Tier 1's SMILES `C=C(/C=C/OC)OC`, s-cis =
|φ(0-1-2-3)| < 90°.
- **0 s-cis** in all 35 preset × `energy_window_kcal` pairs (7 presets × 12, 20, 30, 50, 100). The red
  team's own settings (`ensemble`/`rapid`/`spectroscopic` × 10/100) reproduce its 0. With `max_out`
  2000, `pool_max` 2500 and dedup 0.05 Å it is still 0 (up to 239 members, every |φ| ≥ 157°).
- **Not energy:** after MMFF, the gauche s-cis minimum (φ ≈ ±41°) lies 1.31 kcal/mol above s-trans
  (ADR-0025's torsion-free ETKDG pass, 40 embeds: 27 s-cis, 13 s-trans).
- **Cause:** openconf's torsion rule `crystalff_205` (`[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]`) gives that
  rotor one angle, 180° (± 10° jitter), and openconf's ETKDG seeding uses experimental torsion
  preferences (0/40 s-cis, ADR-0025).
- **What recovers it:** that one rule widened to {180°, +40°, −40°} through openconf's public
  `torsion_library=` argument gives 4/5 s-cis (`rapid`) and 8/10 (`ensemble`, `spectroscopic`) at
  windows 12 and 100. No window setting alone does.
- TJ chose this (Q-T1b A): it is R5a, built in slice 02. Scripts and output stay in resolve's scratch.

### Lead rulings (binding; the lead's brief)

| Id | Ruling |
|---|---|
| C-1 | Metal inputs to openconf use per-ligand bond orders perceived with the metal removed, in R7 (TS) and R11 (species), with a ring-planarity test. Covers the Cu TS, the Q-R1 minimum and GW-1. |
| H-C | An explicit `sampler_used` in records; Q-R2 needs it; re-loaded v0.9.0 records must not claim openconf. |
| H-D | The proline_N test counts DISTINCT, UNMERGED openconf-sourced members only. |
| M-e | "No `--gpu`" means the scheduler's `--gpu` flag is not passed. UMA still runs on the GPU (`device: cuda`, as the Tier plans say) and the in-slot host check does the GPU check. No CPU-UMA plan. |
| M-f | The heavy slice splits: 05 (the lead's "05a": Tier 5 incl. proline_N, the Cu TS and the Cu minimum) and 06 ("05b": Tiers 1–4 reruns). |
| M-h | Correct US-6's claim, or rerun what frozen atoms touch; state which (resolved in T8). |
| CREST-Q4 | (replan 6, delegated by TJ) A new `ts_conformer_search` stage caches CREST output, keyed on the located seed, the frozen set, CREST's options, version and binary sha256; reruns replay it; ADR-0080 amended for `sampler: crest` only (PROPOSED). R26, T24 |
| CREST-Q5 | (replan 6) CREST `$fix` on exactly slice 03's frozen atoms, plus eta's Kabsch placement and frozen reset on EVERY conformer (mandatory). R28, T26 |
| CREST-Q9 | (replan 6) One CREST block per TS template on the v0.10.0 Phase 3 page: openconf vs CREST members on UMA, ΔG‡, RMSD to the seed, the `ts_review` row and the selectivity change. R32 |
| R6-ORDER | (replan 6, settles M-7) **09 → 06 → 10 → 11 → 12 → TJ Phase 3 → 07.** Slice 06 needs nothing from CREST; slice 12 appends its CREST blocks to slice 06's Phase 3 row, and the page goes to TJ after that |
| R6-M4 | (replan 6) Slice 09 located the Cu TS on UMA under the H–C window (two members, m0 and m2) and computed the Cu minimum; the operator committed the candidates at `cfacbb9`. Slice 12 seeds from that located TS and reads slice 09's proof when it lands. R30 keeps a "not located / failed" branch as stop-and-report |
| R6-M5 | (replan 6) The 3960 s per-job ceiling binds every CREST heavy job, Tier 5 included. PM15 measures CREST's own wall plus the UMA searches per template; each CREST plan sets `max_research` (or splits per template) so that projected wall ≤ half the timeout ≤ 1980 s. If no setting fits: stop-and-report to the lead. The ceiling is not raised |
| R6-M6 | (replan 6) Test inputs copied by sha from the probe/builder scratch (never from `tests/candidate_outputs/`) are mechanism inputs only. The Cu "135/135 keep the graph" claim moves out of the unit tests into slice 12's reported numbers. Unit tests pin mechanism only (placement, reset, cache, writer) |
| R6-H1 | (replan 6) Under `sampler: crest`, an unconditional post-reset graph/clash check runs on every start, so broken starts never spend `max_research`. Pinned by a mutation test (T32) |
| R6-H2 | (replan 6) The CREST child runs under its own hard memory cap (`systemd-run --user --scope -p MemoryMax=<cap> -p MemorySwapMax=0` or an equivalent). PM15 measures CREST's peak RSS on the Cu TS and Tier 5 seeds first, CPU-only, through the host line. The UMA job's `--ram-mb` becomes 6144 + that cap (raising allowed; never lower a floor). CREST's scratch is on disk under the eta temp root, never `/tmp` (T31) |
| R6-H3 | (replan 6) Propose lore; don't decide it; prefer designs that need no CANON amendment. Resolve chose the design that needs none (T24); ADR-0016 and ADR-0022 sit in slices 10–11's `lore_refs` as binding |
| R6-CAND | (replan 6) Slice 12 runs into scratch; its hand-back gives copy commands, a sha256 MANIFEST and the commit message; the operator commits (slices 05/09 precedent) |

## 1. Introduction & Goals

**Problem.**
- eta samples conformers only by ETKDG distance geometry, which rebuilds the molecule from bond
  orders: proline_N's anchor embeds 0/10, so Tier 5's proline O/N pair is never gated; a metal minimum
  cannot even be bound (`DetermineBonds` has no d-block valences).
- Frozen atoms are implicit: a template's `constrained_core` is frozen in pre-relaxation and anchors
  the sampler, but nothing says which atoms *must* be frozen. Selectivity-controlling atoms are frozen
  only by an author's choice.
- No record says which sampler produced an ensemble.

**Solution.**
1. openconf 0.0.21 is a core dependency behind a pure adapter (slice 01): deterministic, RNG-isolated,
   version-guarded, with a metal-molecule builder that perceives per-ligand bond orders (C-1).
2. Minima default to openconf only; ETKDG is a keyed option and the recorded automatic fallback for
   organic species (slice 02).
3. Frozen atoms (TJ's definition) are computed, declared through `selectivity_atoms`, recorded, and
   used wherever eta freezes atoms around a TS; TS ensembles default to openconf's frozen-pose search
   only (Q-T2 B); automorphism caps become recorded outcomes (slice 03).
4. Graph-identity species (GW-1) make metal minima plannable; the Cu TS gets TS-only plans and a
   downhill-relaxation recipe; the five-tier harness gains a delta step (slice 04).
5. Two heavy slices rerun everything (05: Tier 5 + Cu; 06: Tiers 1–4), then docs and the verdict (07).
6. **Replan 6 (CREST, TJ Placement-CREST B).** On Tier 5 UMA every openconf TS sample re-converged onto
   its seed's saddle, and on the Cu TS the openconf ensemble was the seed alone (slice 05). The
   architect's probe PM13 found CREST 3.0.2 gives 17 distinct starts on the Cu TS and none new on the
   organic TSs. CREST becomes `sampler: crest`: opt-in, GFN-FF by default, user-provisioned and
   version-checked, cached because it is stochastic, and every conformer is Kabsch-placed and
   frozen-reset (slices 10–11). Tier 5 and the Cu TS rerun on UMA with CREST beside openconf, with one
   reported loose-pucker diagnostic (slice 12). The docs follow (slice 07).

**Audience.** TJ (one delta page per tier × engine; the proline_N answer; the frozen-atom design),
plan authors (`selectivity_atoms`, `identity: perceived_graph`, `sampler`), the v0.10.1–v0.10.5 work
(metal species, the rebase).

### Goals (each gated in §8)

- **G1** Dependency, adapter, determinism, RNG isolation, metal molecule build (R1).
- **G2** Frozen atoms (R2–R3).
- **G3** openconf defaults for minima (R4–R6, R10b) and TS ensembles (R7–R10), dump-stable plans,
  `sampler_used` everywhere, ETKDG kept as an option.
- **G4** Metal species, caps, the Cu data and plans, the delta step (R11–R14).
- **G5** Reruns, proline_N, the Cu TS and minimum, Phase 3 (R15–R18).
- **G6** Docs and verdict (R19–R21).
- **G7** CREST provisioned, licensed, version-checked and cached; its options are dump-stable (R24–R26).
- **G8** CREST wired into the TS ensemble with placement, reset and the post-reset check, recorded
  outcomes and no silent fallback (R27–R29).
- **G9** UMA reruns: Tier 5 and the Cu TS with CREST, the loose-pucker diagnostic, and the Phase 3 CREST
  blocks (R30–R32). Each of "no new member", "Cu not located" and "loose pucker not reproduced" is a
  legitimate reported result.
- **G10** CREST docs: tutorial section, CHANGELOG, roadmap line, citations, and pinned-bounds recorded
  as dropped (R33–R34).
- **G11** TJ's topology rule (replan 7): the Tier 3/4 topology row judges the existing audits, the
  seed-only TS nodes are reported by name, and all ten runs are re-judged offline (R35).

## 2. Confidence Mandate

**Score: 9/10** (buildability). Raised from the draft's 5 by: the licence closure verified twice
(architect, red team at eta's locked rdkit 2026.9.2); determinism measured across both numpy forks for
the organic case (red team L-3); sanitize passing on proline_N (H-5); the C-1 failure found and its fix
measured (7 samples, worst aryl ring 0.026 Å vs 0.448 Å); the Cu TS automorphism counts measured
(6144 full, 128 H-suppressed, below the 100k cap); TJ's Q-N2/Q-R1/Q-R2 answers removing the union
design; every frozen-set call site located at `2f7b09c` (R3).

What stays open, and where it is caught (outcomes, not buildability):
1. **The proline_N answer** may be "not handled" (1–4 samples offline). Reported either way (R17).
2. **Fixture churn and TJ's review load:** every Tier result moves. One delta table per tier × engine.
3. **The Cu TS on eta's engines** (eSEN-optimised): PM4b may show it does not re-locate.
   Stop-and-report (R14). PM4a is closed: UMA confirms one imaginary mode (−783.57 cm⁻¹, the hydride
   H79 → C81), and TJ named the forming bonds (Q-P4 A, T15).
4. **Walls** of the reruns with openconf members: PM5 in slice 04 sets the budgets. No descoping
   (Q-T3 B); a forced pause happens at a slice boundary and is reported.
5. **GW-1** is about 10 `src/` files on the species path.
6. **TS ensembles shrink** to 1–5 members per template (Q-T2 B): every selectivity moves; reported.
7. **Replan 6 (CREST), 9/10 after mediation** (the Draft scored 8). The red team's three Highs are
   closed in the design (T31, T32, T24) and the lead ruled the walls (R6-M5). Open, and caught:
   distinct UMA saddles from CREST are unmeasured (slice 12 reports, gates nothing on "more"); the
   heavy walls and CREST's peak RSS are measured by PM15 before any heavy job, and a plan that cannot
   fit 3960 s is stop-and-report; the runtime licences are read in slice 10.

## 3. Scope

**In:** R1–R23 in 9 slices (§5 Execution checklist). Slice 08 (R22, TJ Q-C10 B) was added by
replan 2 and builds between slices 03 and 04. Slice 09 (R23, TJ Q-HC1 A) was added by replan 5 and
builds between slices 05 and 06. It takes slice 05's requirements 2 (UMA) and 3. Replan 6 adds
R24–R34: slices 10–12 (CREST as an opt-in TS sampler, built after slice 06) and a widened slice 07.

**Out:**
- a `conformers search` command (dropped by Q-O3 B);
- GW-2 metal bond perception (v0.10.4); charged species (v0.10.4);
- racerTS;
- CREST for minima: `ConformerOptions.sampler` (`conformers/options.py:95`) is not widened. TJ Q-R2's
  "fall back to CREST for all molecules" is a later release;
- CREST in T7's automatic fallback chain, or as the TS default (TJ CREST Q1 A);
- GFN2 CREST heavy reruns and Tier 1–4 CREST reruns (TJ CREST Q3 A); `crest_method: gfn2` is built and
  tested offline only;
- any change to slice 03's frozen-atom definition (TJ CREST Q2 A); `restrained_pairs` or any
  distance-restraint concept; UMA inside CREST; CREST's rolling `latest` build;
- the Cu TS review page (the advisor builds it after slice 09);
- option C, TS validation with human verdicts and per-case rules (TJ Q-P4, Q-C1…Q-C7): v0.11.0, a
  README roadmap line only (R21). Only Q-C8's confirm/reject table is in this mission (T16);
- pinned-bounds ETKDG anywhere (dropped, TJ CREST Q6 A);
- frozen atoms on minima (no v0.10.0 step freezes a minimum; the ADR says the concept applies when
  one does);
- re-running the v0.7.0/v0.8.0 enumeration and graft E2Es (T8);
- Membrizard (a future design tool only);
- a metal-aware TS default openconf preset (replan 4: `rapid` samples nothing on the Cu TS). This is
  a polish and roadmap item for a later release. v0.10.0 keeps `rapid` as the TS default for every
  plan, and the Cu TS plans set `transition_metal` explicitly (R14);
- v0.10.1–v0.10.5 case data.

## 4. User Stories (Atomic)

- **US-1** As TJ, I see every Tier 1–5 assertion row, v0.9.0 → v0.10.0, per tier and engine on one
  page, and approve or reject each changed fixture.
- **US-2** As TJ, I see in one reported row whether proline_N now gets **distinct, unmerged**
  openconf-sourced TS members, with the per-preset counts.
- **US-3** As TJ, I see eta re-locate openconf's Cu TS on UMA and GFN2, its frozen atoms per atom
  with their reasons, its ensemble, and the computed Cu minimum relaxed downhill from it on UMA. No
  crash at the automorphism cap.
- **US-4** As a plan author, I declare `selectivity_atoms` on a TS template and see the computed
  frozen atoms in the record. The TS sampler choice is one plan-wide `ensemble_options` setting.
- **US-5** As a plan author, I bind a metal complex as `identity: perceived_graph` with a seed, and
  openconf searches it from that seed with per-ligand bond orders.
- **US-6 (corrected, M-h)** As a maintainer, `sampler: etkdg` gives me v0.9.0's **sampler** with
  v0.9.0's stage options. It does not give v0.9.0's results where the frozen set grew (pre-relaxation
  and graft relaxation now freeze the face closure and `selectivity_atoms`); those differences are
  listed in the Phase 3 deltas.
- **US-7** As TJ, the summary and the review page show which sampler ran for every species and TS
  ensemble, and the reason whenever the ETKDG fallback ran (Q-R2).
- **US-8** As a plan author, I set `ensemble_options.sampler: crest` and get CREST-sourced TS samples
  with frozen atoms held: `crest:<k>` sources; frozen atoms byte-equal to the seed in every sample;
  the record says `sampler_used: crest` with the version and binary sha256.
- **US-9** As a plan author without the CREST binary, my CREST plan is refused before the lock and any
  engine call, with a hint naming the asset and its sha256: `crest_binary_unavailable` or
  `crest_version_mismatch`; no stage row, no scheduler record, no lock.
- **US-10 (M-8)** As a maintainer, rerunning a CREST plan gives the same ensemble: the second run hits
  the `ts_conformer_search` row; the ensemble projection minus {`crest_cache_hit`, timings} is
  byte-equal; no CREST *search* subprocess runs (counted by the fake binary); the `--version` probe
  still runs.
- **US-11** As TJ, I see per TS template the openconf and CREST members on UMA side by side, with ΔG‡,
  RMSD to the seed, the confirm/reject row and the selectivity change (Tier 5 × 4 + the Cu TS).
- **US-12** As TJ, I learn whether proline_N's loose-pucker start is a distinct UMA TS, without the
  frozen-atom rule changing (a reported row).
- **US-13** As a user, the tutorial shows how to provision and turn on CREST, what the placement and
  reset do, and the measured result.
- **US-14** As a plan author, a failing CREST run stops that TS node with `seed:crest_failed:<code>`
  and never silently switches sampler. It is not on ADR-0050's allow-list, so under
  `ts_fallback_bool: true` (Tier 5 sets it) the next template is **not** tried; that is intended.

## 5. Technical Specifications

### Finding dispositions

**Rev 0 report** (status per rev 1's verdict table; superseded items are closed by TJ's answers):

| Id | Disposition |
|---|---|
| H-1 | Accepted, with H-C's correction: omit-at-default serializers + the byte-equality test (R4, R7), plus `sampler_used` in records (R4c) |
| H-2 | Accepted: flat scalar keys; TS sampling plan-wide; US-4 corrected (R4, R7) |
| H-3 | Accepted: seed ≥ 1 under openconf, RNG save/restore, not thread-safe (R1) |
| H-4 | Closed by TJ Q-N2 B (openconf only); consequences in H-A, M-b |
| H-5 | Accepted, tightened by H-D (R17) |
| H-6 | Accepted (R10, R12); the Cu TS does not reach the cap (128 / 6144), so the cap path is proven by synthetic tests |
| M-1 | Superseded (Q-O4 B); the wording note is carried to v0.10.3 |
| M-2 | Accepted with M-e's precedence (R8) |
| M-3 | Accepted: topology record-only for metal species (R11) |
| M-4 | Accepted: derived `pool_max`; refusal at plan validation (R1) |
| M-5 | Accepted, replaced by C-1 (R7) |
| M-6 | Accepted (SR-2, SR-5) |
| M-7 | Done by resolve: `git grep -l max_research feature/eta-rxncat-v0.10.1 -- tests/fixtures/v0.10.1` lists `cpa-aza-cope-falcone2021.{gfn2,uma}/scheduler_run.json`; the rebase's byte test must cover them (§5 Conflicts) |
| M-8 | Accepted, refined by M-f (7 slices, two heavy) |
| M-9 | Accepted: SOURCES with the file sha256 `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604`; re-location; PM9 (R14) |
| L-1…L-7 | Accepted as the rev 1 §0.2 rows; L-6 is now the default path (R5) |
| Q-N1 | Closed: TJ un-shelved CREST as a future fallback (Q-R2) |

**Rev 1 delta report:**

| Id | Disposition |
|---|---|
| C-1 | Accepted (lead ruling): per-ligand bond orders with the metal removed, `DetermineBonds` at charge 0 then +1 then −1, accepted only if connectivity equals the perceived graph; metal–ligand bonds single; an undeterminable ligand is the closed failure `openconf_ligand_bond_orders_failed`; Cu TS ring-planarity test < 0.1 Å (R1c, R7, R11) |
| H-A | PM10 found the cause (torsion rule `crystalff_205`); TJ Q-T1b A: the diene supplement restores s-cis and Tier 1's full gate on the openconf default (R5a, R13) |
| H-B | TJ Q-T2 B: openconf samples only; shrinkage reported (R7) |
| H-C | Accepted (lead ruling): `sampler_used` (+ `sampler_fallback_reason`) on every conformer set and TS ensemble result; absent reads as legacy `etkdg` and is omitted from dumps, so re-loaded v0.9.0 records say ETKDG (R4c) |
| H-D | Accepted (lead ruling): `handled` iff ≥ 1 distinct, unmerged `openconf:` member passes the unchanged gates on the seed's face on UMA (R17) |
| M-a | Accepted: `sampler` never enters stage options; the openconf path adds its keys and the openconf version; the ETKDG path is v0.9.0's exactly; both tested (R4) |
| M-b | Accepted: ADR-0025 supersede **proposed** (kept: own dedup, mirror degeneracy, seeds never removed); §6's "DO NOT drop the ETKDG passes" deleted; the s-cis test shows recovery with the supplement and 0 without it (R5a) |
| M-c | Accepted with resolve's scope (T7): the fallback covers organic minima **and** organic TS ensembles; closed trigger list; payload carries `sampler_used`; metal inputs stop clearly; ADR-0050 not amended |
| M-d | Accepted: the deterministic recipe T9 (R14b) |
| M-e | Lead ruling (above); and an explicit `openconf_max_out` in a heavy plan takes precedence over R8's metal default (R8) |
| M-f | Lead ruling: slices 05 and 06 |
| M-g | TJ Q-T3 B: no descoping, so no TJ decision can be undone by a cut; the date's source is the lead's brief (TJ's goal "ship as many versions as possible before the reset") |
| M-h | Resolved by T8: US-6 corrected; v0.7.0/v0.8.0 enumeration/graft E2Es are not rerun; their unit/integration tests are classified by PM7; Tier 4 (e2e8) is the rerun that exercises the graft path |
| M-i | Accepted: for metal-containing inputs the post-optimisation and merge RMSD is heavy-atom only over H-suppressed automorphisms, recorded `rmsd_heavy_atom_only: true` (R10) |
| L-a | Accepted: `provisional` σ propagates to every ΔG/ΔG‡/ΔΔG‡ row that uses it (R12) |
| L-b | Accepted: CREST wording updated (CONFLICTS stale), README roadmap line (R21); rebased v0.10.1 tests may lose classes (§5 Conflicts) |
| L-c | Accepted: the page and tutorial say frozen atoms are held in sampling and pre-/graft relaxation, never in P-RFO (R3) |
| L-d | Accepted: the tutorial declares only atoms a source names; proline's acid O/H are already in `N_Anti_12`'s `constrained_core` and it says so (R20) |

**Replan 6 report (CREST amendment; 3 High / 9 Medium / 11 Low).** The lead ruled the Highs, M-4…M-7
and the order; resolve mediated the rest under the skill.

| Id | Disposition |
|---|---|
| H-1 | Accepted (R6-H1): T32, a pure post-reset check (`same_chemistry` against the seed's bonds, forming pairs excluded, plus `find_clash`) runs under `crest` whatever `seed_checks` says, before the pre-dedup and the `max_research` cut. Excluded starts are counted `crest_excluded_bond_changed` / `crest_excluded_clash`. R27's "clash" wording corrected. Mutation pin X1 (R28). R30 gates "every kept CREST start has the seed's graph" |
| H-2 | Accepted (R6-H2): T31. PM15 measures peak RSS; the runner wraps the child in a memory-capped scope; the heavy job's `--ram-mb` = 6144 + cap; temp root on disk, a tmpfs root refused before the lock |
| H-3 | Accepted (R6-H3), by a design that needs no amendment: threads, timeout and the memory cap are runtime arguments, recorded and never keyed (ADR-0016 holds); the search is keyed under the TS engine's own stage and identity with CREST's identity in `options`, the precedent of the species `conformer_search` stage (`orchestrator/species.py:690`), so `EngineTag` is unchanged (ADR-0022 holds). `StageKind` gains `ts_conformer_search` additively, the ADR-0038 precedent. `crest_threads`, `crest_timeout_s` and `crest_ewin_kcal_mol` are not plan keys (T22, T24) |
| M-1 | Accepted: the cache holds the **raw** block; one pure `place_and_reset(block, seed, frozen)` is called only inside the `crest` branch of `search_ts_samples`, so a fresh run, a cache hit and R31 all go through it; mutation pin P1. The `ts_sampler.py:557` trap (`if used != "openconf"` runs ETKDG) is rewritten as an explicit match on the sampler and closed by a test that runs `search_ts_samples` with `sampler="crest"` and asserts no `perturb:` / `fragment_embed:` / `openconf:` source (R27). `_collinear` guards a degenerate frozen set (< 3 atoms or collinear): translation-only fit, recorded |
| M-2 | Accepted: SR-4 gains a CREST clause; SR-2's scope gains PM15, slice 12, the `crest` E2E of slices 10–11 and their audits; the in-slot host check counts a long-lived `crest` process as heavy (the check is the builder's script, outside the repository; slice 10 records the change in its proof) |
| M-3 | Accepted, following ADR-0045/0050: the check sits in a sibling of `_check_plan` called at `scheduler.py:1567`, before the lock; `bind_plan` stays pure. It raises `CrestUnavailableError` (a subclass of `EngineUnavailableError`) with a code. A binary missing at run time propagates as that error, like xtb. `seed:crest_unavailable` is dropped. "Changed mid-run" is not detected (the sha is computed once per process) and the spec says so |
| M-4 | Lead ruling R6-M4 (R30) |
| M-5 | Lead ruling R6-M5 (R30, PM15). Resolve adds: each heavy job runs on a copy of the slice's kept store (slice 05's Tier 5 UMA store, slice 09's Cu UMA store) when it exists, matched by sha, so the seeds and minima are cache hits and the CREST work is the only new work; otherwise a fresh store, and PM15 counts the seed |
| M-6 | Lead ruling R6-M6 (R26 fixtures, R28 tests, R30) |
| M-7 | Lead ruling R6-ORDER |
| M-8 | Accepted: US-10 reads "the ensemble projection minus {`crest_cache_hit`, timings} is byte-equal, and no CREST *search* subprocess runs (counted by the fake binary); the `--version` probe still runs" |
| M-9 | Accepted: slice 12's audit replays from the builder's kept store (copied and matched by sha); every template then reports `crest_cache_hit: true` and no search runs. Real-binary CREST runs in audits only through the host line (the slices 10–11 `crest` E2E). Lore item 11 carries it |
| L-1 | Accepted: `crest.impl: 1` keyed (ADR-0016's `engine_impl` pattern) |
| L-2 | Accepted: the payload stores argv with the binary as `crest` and relative file names, and no stdout tail; a failure message replaces the temp dir with `<tmp>` |
| L-3 | Accepted: CREST energies (Eh) live only in the cache payload as `energies_hartree`; `TSSample.ff_energy_kcal_mol` stays None for `crest:` samples (T30) |
| L-4 | Accepted: `_check_sampler` becomes a match on the sampler with one test per sampler × foreign key; one rule (`model_fields_set` and not None, as `openconf_option_with_etkdg`) for `openconf_option_with_crest` and `crest_option_without_crest`; `_TS_ADDED_KEYS` gains `crest_method` |
| L-5 | Accepted: R31 classifies the pucker by the signs of the 2nd and 3rd ring torsions and takes the largest heavy-atom RMSD to the seed **among the other-pucker starts** |
| L-6 | Accepted: the blast radius adds `orchestrator/scheduler.py`, `pyproject.toml`, `tests/conftest.py`, `tests/e2e/acceptance_record_v0100.py`, `docs/licence-inventory.md` and the amended pinned-literal test `tests/unit/core/test_ts_models.py:181–191` (old-vs-new mutation check). `test_core_potential_result.py:242–243` is untouched because `EngineTag` is (H-3) |
| L-7 | Accepted: the fields go on `TSEnsemble` (`ts_ensemble.py:821–851`), omitted at None |
| L-8 | Accepted: the CREST E2E requires `ETA_RXNCAT_CREST` set, not a PATH hit; G7 names the command (`-m crest`), which must exit ≠ 0 and ≠ 5 with the variable unset under acceptance |
| L-9 | Accepted: `start_new_session=True`, `os.killpg` on timeout, the temp dir removed in `finally` |
| L-10 | Accepted as a reported measurement in slice 10 (two `-T 1` GFN-FF runs on the proline_N seed, CPU, through the line). Caching stands either way (CREST-Q4) |
| L-11 | Accepted: `crest_ewin_kcal_mol` dropped; CREST's default window runs |
| Process | The red team's in-place edit of its own report is noted; not a finding about the Draft |

### Resolved trade-off log

| # | Trade-off | Decision | Why |
|---|---|---|---|
| T1 | Minima default | `ConformerOptions.sampler: Literal["openconf","etkdg"] = "openconf"` (TJ Q-N2 B) | TJ |
| T2 | Plan stability | Every new key omitted from dumps at its default; `plan_sha256` of every committed plan unchanged; byte-equality test over all committed plans and fixtures (H-1) | Keeps old plans addressable |
| T3 | Absent key meaning changes | Records carry `sampler_used`; absent = legacy `etkdg`; the ADR states `plan_sha256` does not identify the sampler across eta versions (H-C) | Honest records |
| T4 | Stage options | `sampler` never keyed; ETKDG path = v0.9.0 bytes; openconf path = v0.9.0's dict ∪ the effective `openconf_*` keys ∪ `openconf_version` (rdkit already keyed) (M-a) | ETKDG cache rows stay valid; the two paths never collide |
| T5 | TS default | `TSEnsembleOptions.sampler: Literal["openconf","etkdg"] = "openconf"`; openconf frozen-pose samples only; no perturbations, no ETKDG embeds (`n_embed`, `n_perturb`, `perturb_sigma_angstrom` unused under openconf, kept in dumps) | TJ Q-T2 B |
| T6 | Frozen atoms | active ∪ face closure ∪ `selectivity_atoms`, recorded with reasons; used by sampler, ensemble pre-relaxation and run-plan graft relaxation; `active_atom_indices` unchanged | TJ Q-O5; ADR-0035/0047 gate meaning kept |
| T7 | Q-R2 scope | Trigger codes (closed): `openconf_sanitize_failed`, `openconf_no_conformers`, `openconf_atom_order_changed`, `openconf_ligand_bond_orders_failed`, `openconf_error:<Class>`. Organic (no atom with Z in 21–30, 39–48, 57–80, 89–112) minima **and** TS ensembles fall back to v0.9.0's ETKDG path with the same options, recorded `sampler_used: etkdg_fallback` + reason. Metal-containing inputs never fall back: a species node fails `openconf_failed:<code>`; a TS node stops `stopped:openconf_failed:<code>` (not on ADR-0050's allow-list, so no amendment). `openconf_version_mismatch` and plan-validation codes are never fallback triggers | TJ: "fall back to ETKDG for organic molecules"; "metal-containing species … fails with a clear error". Resolve's reading of "organic" includes TS ensembles (the red team's recommendation); the lead may route a different reading to TJ |
| T8 | M-h reach | US-6 corrected; frozen atoms reach the TS sampler, ensemble pre-relaxation and run-plan graft relaxation; EnumerationPlan templates get parts 1+2 (no declared field; DISCREPANCIES follow-on). v0.7.0/v0.8.0 E2E fixtures stay as their releases' records and are not rerun; PM7 classifies their unit/integration tests | Bounded heavy spend; honest claim |
| T9 | Q-R1 recipe | See R14b | Deterministic, invents no chemistry |
| T10 | Metal dedup | heavy-atom RMSD over H-suppressed automorphisms, recorded (M-i) | No methyl-rotor duplicates in the Boltzmann sum |
| T11 | Heavy runs | Two heavy slices (M-f); UMA on `device: cuda` without the `--gpu` flag (M-e); Tier plans keep the preset's `openconf_max_out` unless PM5 says a job would not fit; the Cu plans set it explicitly; PM5 sets the timeouts | Lead rulings; R13's unchanged plans |
| T12 | Tier 1 | Plans unchanged (openconf default + `diene_v1`); the class row unchanged (both classes gated); a reported with/without-supplement row (R16b) | TJ Q-T1 B, Q-T1b A |
| T14 | s-cis on the openconf default | An eta-side keyed torsion supplement `diene_v1`: openconf's default `TorsionLibrary` with rule `crystalff_205` widened to {180°, +40°, −40°} (equal weights), passed through the public `torsion_library=` argument; no fork, no vendoring; default on, keyed, recorded | TJ Q-T1b A; PM10 |
| T13 | Fixture placement | C-1's builder and the Cu TS file land in slice 01, so slice 03's metal TS tests and slice 04's plans have them | Dependency order |
| T15 | Cu TS forming bonds (replan; PM4a stopped) | Named from the chemistry, (P,P)Cu–H adding across the terminal alkene C80H2=C81: **H79–C81 and Cu78–C80** (0-based in the committed xyz), checked against the UMA mode, not derived by R14's old ±0.05 Å rule. `constrained_core` = Cu78, H79, C80, C81. R14b's reactant side = the end where H79–C81 lengthens. PM4a evidence: 1 imaginary mode at −783.57 cm⁻¹; largest mover H79, whose displacement has cos 0.984 to H79→C81; H79–C81 is 1.667 Å at the TS, 1.612 Å at plus and 1.723 Å at minus; Cu78 moves little (relative amplitude 0.02; Cu78–C80 2.071/2.076 Å), so Cu78–C80 is the chemistry's pair, not the mode's; `perceive_bonds` gives the same 104 bonds at the TS and both ends (H79–C81's cutoff is 1.52 Å) | TJ Q-P4 A. The old rule fails because the step is too small to cross the connect-the-dots cutoffs, not because the mode is wrong |
| T16 | TS confirm/reject table (Q-C8) | Every gated TS in the Phase 3 batch (all tiers × engines, and the Cu TS) is listed with its id, imaginary frequency, bond-distance changes along the mode, its xyz and mode files, and an empty TJ verdict. All of it is computed on CPU from each run's own store (stored Hessian, `normal_modes`); there is no new heavy job. The step is built and tested offline in slice 04 (R13b), run by slices 05 and 06, and carried in the Phase 3 row (R18) | TJ Q-C8 A, the bridge to v0.11.0 |
| T17 | PM2 across numpy forks (slice 01 audit F2) | Byte-equal **within** each fork (same fork, two calls). **Across** forks, equal within 1e-6 Å per coordinate | Measured: max \|Δ\| 1.1e-9 Å between 2.4.6 and 2.5.5, with differing coordinate sha256s. 1e-6 Å leaves about 900× margin and is still 5 orders below the 0.125 Å RMSD dedup and the 6-decimal xyz. v0.9.0 slice 11 precedent: last-bit fork noise is compared with a measured tolerance, never re-pinned |
| T18 | Donor–metal bonds in the openconf build (slice 01 audit F4) | (a): in `build_openconf_mol`, a bond to a metal from a ligand atom whose ligand-only determination leaves it closed-shell (0 radical electrons) is added as DATIVE (donor → metal); any other metal bond stays SINGLE. So the Cu TS's P→Cu is dative like the alkene's, the P radicals go, and Cu–H79 stays single. Built in slice 03 (R10c) | (a) is preferred over recording radicals as harmless: openconf's FF should not see phantom radicals. Slice 03 already touches `src/eta_rxncat/conformers/**` |
| T19 | openconf's second search (slice 01 audit F3) | PM5's projected walls (and so its timeouts) count the second seeded search that `generated_before_truncation` runs whenever a cut is possible (up to 2× openconf's wall) | Measured by the audit; a timeout must not be set from half the work |
| T20 | Structure identity allows H relabelling (replan 2; TJ Q-C10 B) | One deterministic rule, `same_chemistry`: same chemistry iff the heavy-atom bonds match by index (forming pairs ignored) and each heavy atom has the same H count; H labels may permute (each heavy atom's own H keep their labels; incoming H take its missing labels in ascending order). Closed reasons otherwise: `heavy_bonds_differ`, `h_not_single_parent`, `h_count_differs`, `protected_h_moved` (an H in a forming bond or the active atoms never moves). Used at `connectivity_changed`, `bond_changed:pre_relax`, `bond_changed:ts`, the seed check and `audit_structure` (ADR-0074 amended, lore item 8). An accepted sample's coordinates are relabelled before the face, orientation and merge steps; no engine input is permuted, so keys, cache rows and G are unchanged (replan 3, R22b: one exception, the template-fallback seed start accepted by relabelling at `seed:bond_changed:pre_relax`, which is relabelled to the template labels; that template fell through before, so no existing key changes). Recorded as `identity_rule` + moved pairs, omitted at defaults. Slice 08, built after 03 and before 04, so the 05/06 reruns use it | TJ: "Fix now in v0.10.x". PM11: 11/11 against TJ's v2 verdicts; dedup merges O_13 s2/s10 onto s7 only after relabelling. The lead placed it in v0.10.0 because openconf's 1–5 samples per template make a false rejection costly |
| T21 | Forming H–C window (replan 5; TJ Q-HC1 A) | `("C", "H"): (1.2, 1.9)` in `FORMING_DISTANCE_WINDOWS_ANGSTROM`, for every forming H–C bond. Other X–H pairs keep the global window until a release measures them; C–C, C–N and C–O are unchanged. No plan field, so no plan sha256 moves; only the two Cu TS plans have a forming H–C bond, so every committed dump stays byte-equal. Slice 09, built after 05 and before 06; Tiers 1–4 have only C–C forming bonds, so slice 06 is unaffected | PM12: all 7 good TSs with a listed H–C (1.2695–1.4351 Å) and the Cu TS (1.520–1.667 Å) are inside; the 5 TS5RR/TS5SS form C3–C71 and move H86 between O69 and N85 (no H–C); the one H–C outside is a TJ "bad" (2.07 Å). L1_R (1.2695 Å, not committed) clears the lower bound by 0.07 Å, under ADR-0077's 0.10 Å rule, noted for the release that commits it |
| T22 | Where CREST plugs in (replan 6) | `TSSampler` (`core/selectivity_models.py:100`) becomes `Literal["openconf","etkdg","crest"]`; `SamplerUsedName` (`:114`) gains `"crest"`; the default stays `"openconf"`. The minima `Sampler` alias is untouched. The only new plan key besides the value is `crest_method` (H-3, L-11) | TJ CREST Q1 A, Q4 A |
| T23 | Purity (replan 6) | The CREST subprocess and its cache live in the orchestrator (`_CrestSearch` beside `_PreRelax`, `orchestrator/ts_ensemble.py`). `search_ts_samples` stays pure: under `crest` it receives the raw conformer block as an argument, calls `place_and_reset`, the post-reset check and the shared tail. The new I/O module is `conformers/crest_sampler.py` (writer, runner, parser, binary resolution); its pure parts are unit-tested without the binary | The existing pure/cached split; M-1 |
| T24 | Non-determinism and the key (replan 6; lead CREST-Q4; H-3) | CREST at `-T 8` is stochastic (38 vs 44 conformers, PM13), so the **raw** block is cached under `StageKind` `ts_conformer_search` (additive, ADR-0038 precedent). The stage is `_with_kind(engine.stage, "ts_conformer_search", options)` keyed with the TS engine's identity, as the species `conformer_search` stage is (`species.py:690`): no new `EngineTag` (ADR-0022 holds). Keyed `options`: `crest.version`, `crest.binary_sha256`, `crest.method`, `crest.cinp_sha256`, `crest.impl` (1). Threads, timeout and memory cap are runtime arguments, recorded, never keyed (ADR-0016 holds) | A hit replays; a kind of its own never collides with xtb rows |
| T25 | Walls (replan 6; lead R6-M5) | Every CREST heavy job's timeout ≤ 3960 s, Tier 5 included. PM15's projection per job = Σ over templates of (CREST wall + min(kept distinct starts, `max_research`) × per-sample UMA wall) + the seed and minima work not served from the copied store; timeout = 2 × projected. Each CREST plan sets `max_research` (an existing key; the Cu plan starts from 4) so it fits, or the job splits per template into separate plan files. If none fits: stop-and-report. Members beyond `max_research` are counted and reported, not searched | PM5's sizing rule; no new key |
| T26 | Freeze (replan 6; lead CREST-Q5) | `$fix` = slice 03's `frozen_atoms` exactly; `$metadyn` = the complement; `--subrmsd`. After CREST, every conformer is Kabsch-placed on the frozen atoms onto the seed (`_kabsch`, `ts_sampler.py:371`), its drift recorded, then its frozen atoms reset to the seed exactly. Unconditional, also when drift is 0. A frozen set with < 3 atoms or collinear (`_collinear`, `:280`) gets a translation-only fit, recorded | PM13: drift 0.03 Å (organic), 0.11 Å (dma_O), 0.27 Å (Cu), rotated frame |
| T27 | Failure policy (replan 6; M-3) | CREST never falls back. A binary missing or of the wrong version: refused before the lock (`CrestUnavailableError`, a subclass of `EngineUnavailableError`, codes `crest_binary_unavailable`, `crest_version_mismatch`, `crest_tmpdir_on_tmpfs`); at run time the same error propagates, as xtb's does (ADR-0045/0050). A search that runs and fails stops the node with `seed:crest_failed:<code>`, `<code>` ∈ {`exit_<n>`, `timeout`, `no_output`, `parse`, `atom_order_changed`}; not on ADR-0050's allow-list. Failures are never cached | TJ CREST Q1 A; ADR-0050 followed as written |
| T28 | Method (replan 6) | `crest_method: Literal["gfnff","gfn2"] = "gfnff"`. eta re-searches every start on the plan's engine, so CREST's method only proposes starts | TJ CREST Q4 A; PM13: same distinct count at ~1/17 the wall |
| T29 | Pin (replan 6) | `crest --version` must print 3.0.2, else `crest_version_mismatch`. The binary's sha256 is computed once per process, recorded and keyed; a mid-run binary change is not detected. The release asset sha256 `8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d` is pinned in the provisioning hint and the licence inventory. A different build of 3.0.2 runs and keys its own rows | TJ CREST Q5 A; ADR-0021 |
| T30 | CREST energies (replan 6; L-3) | Kept only in the cache payload as `energies_hartree`; `ff_energy_kcal_mol` stays None on `crest:` samples; never reported, windowed, weighted or thermo-used | As openconf's FF energies (M-2) |
| T31 | Memory and scratch (replan 6; lead R6-H2) | The runner wraps the child as `systemd-run --user --scope --quiet -p MemoryMax=<cap>M -p MemorySwapMax=0 <crest …>` when a cap is given (runtime `ETA_RXNCAT_CREST_MEMORY_MAX_MB`; required in every heavy CREST job). PM15 measures CREST's peak RSS (`/usr/bin/time -v`) on the Cu and Tier 5 seeds; cap = ⌈1.25 × the largest peak⌉ to 256 MiB; the UMA job's `--ram-mb` = 6144 + cap; the lead confirms with the timeouts. The temp root is `TMPDIR`; a root on tmpfs is refused before the lock (`crest_tmpdir_on_tmpfs`). A cap kill is `seed:crest_failed:exit_<n>` and stop-and-report | The probe never measured CREST's peak; `/tmp` is tmpfs on this host |
| T32 | Post-reset check (replan 6; lead R6-H1) | Under `crest`, after placement and reset and before pre-dedup and the `max_research` cut, every start is checked whatever `seed_checks` says: `same_chemistry` (ADR-0085's rule) against the seed's `perceive_bonds` graph with forming pairs excluded, and `find_clash` (`ts_ensemble.py:240`). A failing start is excluded and counted (`crest_excluded_bond_changed`, `crest_excluded_clash`). On the plan path `seed_checks` is False (`scheduler.py:1079`), so without this broken starts would spend `max_research` | Red team H-1 |
| T33 | Heavy-run store (replan 6; M-5) | Each heavy CREST job runs on a copy of the kept store of the openconf run it is compared with (slice 05's Tier 5 UMA store; slice 09's Cu UMA store), matched by sha and recorded, so seeds and minima are cache hits and the CREST samples are the only new search; if a store is gone, a fresh store, and PM15 counts the seed work | Same seed for both samplers; fits the ceiling |
| T34 | Topology row over existing audits (replan 7; TJ Topology-R7) | A tiny new slice 13 runs after 06 and before 10, instead of a step 0 in slice 10. It is just as soon (13 is next in line) and as offline, but slice 10 stays CREST-only. A step 0 would widen slice 10's touches to the harness, the acceptance record and the operator-committed Tier 3/4 sets, so one audit would judge two unrelated changes. "Seed-only" is read from the record (the node's units have an ensemble and their `samples` hold only the seed), never inferred from a missing audit: a failed seed, or drawn samples with no audit, still fail the row as in v0.9.0. One pure scan feeds both the gate and the reported companion | TJ's rule exactly; nothing silently passes |

### Requirements

#### Slice 01 — dependency, adapter, metal molecule build, Cu data

- **R1 Dependency (Q-O1 A).** `openconf==0.0.21` in `dependencies`; `requires-python =
  ">=3.12,<3.14"`; the lock regenerated in the same commit (L-4). **PM6:** the lock diff changes only
  openconf and the removed `< '3.12'` forks; any version move on 3.12 is stop-and-report. Licence
  inventory row: openconf MIT; closure numpy / rdkit 2026.9.2 / Pillow (L-1); "CSD-derived torsion
  statistics as redistributed in RDKit (BSD-3)" (L-2). `tools/licence_gate.py --profile base` exits 0
  listing openconf 0.0.21 MIT. README Installation: Python 3.12–3.13. CHANGELOG gets a **Breaking**
  section (filled by slice 07).
- **R1a Adapter** `eta_rxncat.conformers.openconf_sampler` (public openconf names only:
  `generate_conformers`, `generate_conformers_from_pose`, `ConformerConfig`, preset configs).
  - Input contract: an RDKit mol with explicit H and `NoImplicit` on every atom (L-5), in eta's atom
    order; a test shows a mol without `NoImplicit` is refused.
  - `search_minimum(mol, settings)` and `search_from_pose(mol, frozen, settings)` return coordinates in
    eta's atom order, `ff_energy_kcal_mol` (provenance only) and `generated_before_truncation` (M-2).
  - Settings from the flat keys: `preset`, `max_out`, `pool_max = max(preset.pool_max, max_out)` unless
    set, `n_steps`, `energy_window_kcal_mol`, `random_seed` (≥ 1), `num_threads = 1`.
  - Determinism (H-3): saves and restores `random.getstate()` and `np.random.get_state()` in a
    `finally`; not thread-safe (docstring: one call at a time per process). Tests: two calls
    byte-equal; global RNG state unchanged across a call; seed 0 refused.
  - Version guard: `importlib.metadata.version("openconf") == "0.0.21"` else
    `openconf_version_mismatch` (an install fault, never a fallback trigger).
  - Errors map to the closed codes of T7 (`openconf_error:<Class>` for anything else openconf raises).
  - Exit plan (L-7): exact pin + lock hash; an upgrade is its own slice; fallback is vendoring the MIT
    package with its and RDKit's notices.
- **R1b Determinism across forks:** the adapter tests pass under both uv.lock numpy forks (2.4.6 with
  the extras, 2.5.5 without); the proof runs both (SR-4).
- **R1c Metal molecule build (C-1).** `build_openconf_mol(state, bonds)` in the adapter module:
  - organic fragment: `DetermineBonds` at charge 0 (as `ts_sampler._fragment_mol` does);
  - a fragment containing a metal (T7's Z set): remove the metal(s), split into ligands, run
    `DetermineBonds` per ligand at charge 0, then +1, then −1, accepting the first whose connectivity
    equals the perceived graph's; metal–ligand bonds single; `NoImplicit` everywhere;
  - a ligand that cannot be determined: `openconf_ligand_bond_orders_failed` (closed; metal inputs
    therefore fail clearly under Q-R2);
  - connectivity and `perceive_bonds` are never changed (§6).
  - Test on the Cu TS: the build sanitizes; with Cu plus its first shell frozen, every
    `search_from_pose` sample has its worst aryl ring < 0.1 Å out of plane (red team: 0.026 Å with
    this build vs 0.448 Å single-bond) and frozen atoms byte-equal; the radical count is recorded.
- **R1d Cu TS data (Q-O4 B, M-9).** `tests/e2e/data/openconf_cu/hydrocupration_ts.xyz`, byte-exact
  from openconf tag v0.0.21 (sha256 `09a88294cc6db72d788264a90e7a62d6a35dfbc35eab03aaa619e4247eb9a604`;
  added in commit `73090f0`; a test fixture, not in the wheel). `SOURCES.md`: repo URL, tag, commit,
  sha256; the MIT notice (Rowan / Corin Wagen); "optimised with OMol25 eSEN-small; no paper; a
  reproducibility example, not a literature comparison"; **PM9**: the OMol25 / eSEN-small model terms
  read at their source (URL and the relevant text quoted). If they restrict use or redistribution of
  model outputs: stop-and-report before committing the file.

#### Slice 02 — openconf minima default, fallback, `sampler_used`

- **R4 Flat keys and dump stability (H-1, H-2, M-a).** `ConformerOptions` gains `sampler:
  Literal["openconf","etkdg"] = "openconf"`, `openconf_preset` (default `"ensemble"`),
  `openconf_max_out: int | None`, `openconf_pool_max: int | None`, `openconf_n_steps: int | None`,
  `openconf_energy_window_kcal_mol: float | None` (None = the preset's),
  `openconf_torsion_supplement: Literal["diene_v1","none"] = "diene_v1"` (R5a). All scalars, written in
  `conformer_options`. Each is omitted from every dump at its default.
  - Validation codes: `openconf_option_with_etkdg` (an `openconf_*` key with `sampler: etkdg`);
    `openconf_seed_not_positive` (seed 0 under openconf); `openconf_max_out_exceeds_pool`.
  - Stage options: `sampler` never; ETKDG path exactly v0.9.0's (`as_stage_options()` byte-equal,
    tested); openconf path = v0.9.0's dict ∪ effective `openconf_*` values (including
    `openconf_torsion_supplement`) ∪ `openconf_torsion_supplement_sha256` ∪ `openconf_version`.
  - A unit test re-dumps every committed plan and fixture (YAML and JSON) under `tests/fixtures/` and
    `tests/e2e/data/` and asserts byte equality (slice 03 extends it to `TSEnsembleOptions`).
- **R4c `sampler_used` (H-C, Q-R2).** `SpeciesConformerRecord` (`run_plan_models.py`) and the
  `conformer_search` payload gain `sampler_used: Literal["etkdg","openconf","etkdg_fallback"] | None`
  and `sampler_fallback_reason: str | None`, plus `torsion_supplement: str | None` and
  `torsion_supplement_sha256: str | None` (set whenever openconf ran; Q-T1b A), all omitted when None.
  New results always set
  `sampler_used`; a loaded record without it reads as `etkdg` (a property; a test loads a v0.9.0
  fixture and asserts `etkdg`). RunData v1 conformer section gains both (additive, ADR-0049); the
  bundle's conformer view shows them; `eta-rxncat summary` gains a `samplers` table
  (`plan_sha256,node_id,level_id,kind,sampler_used,sampler_fallback_reason`) and the matching
  `summary.json` key; existing CSVs unchanged.
- **R5 Pool (Q-N2 B).** `openconf`: seeds first (never removed), then openconf members
  (`origin="openconf"`), then eta's pre-dedup; ETKDG not run. `etkdg`: v0.9.0 exactly. Stage key
  (L-6): under `openconf`, `species.py:658`'s first-`etkdg`-member line becomes the first `openconf`
  member (named code change); under `etkdg` unchanged.
- **R5a Diene torsion supplement (TJ Q-T1b A, T14).** In the adapter module: `DIENE_V1` = openconf's
  default library (`openconf.TorsionLibrary()`, public) with the rule named `crystalff_205` (SMARTS
  `[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]`) replaced by a `TorsionRule` with the same SMARTS, angles
  {180, 40, −40} and equal weights; every other rule unchanged and in order. If openconf's library has
  no rule of that name and SMARTS: `openconf_torsion_supplement_mismatch` (a guard, never a fallback
  trigger). Its sha256 is over the canonical JSON of the replacement rule. Passed through the public
  `torsion_library=` argument of both adapter calls (minima here; slice 03's TS path uses the same
  key). `none` passes openconf's default library.
  - **Tests (PM10's numbers):** on `C=C(/C=C/OC)OC` and butadiene, `diene_v1` gives ≥ 1 s-cis member
    and `none` gives 0, at `random_seed` 42, one thread (PM10 measured 8/10 for `ensemble`, 4/5 for
    `rapid`, 0 without); exact counts recorded in the proof for both numpy forks; a test that
    `etkdg` still gives > 0.
  - **Coverage, stated in docs:** it covers a single bond between two sp² carbons where one end is a
    terminal `=CH2` (the rule's SMARTS). It does **not** cover conjugated rotors that match another
    CrystalFF rule first or none (e.g. dienes without a terminal `=CH2`, enones and other heteroatom
    conjugation, aryl–vinyl), and openconf's ETKDG seeding still uses experimental torsion preferences.
    The slice records, for every Tier 1–5 species, which rule each conjugated rotor matches.
- **R6** Downstream unchanged: engine optimisation of every survivor, topology audit, dedup, mirror
  degeneracy, window, weights. Fake-engine species tests run on the new default.
- **R10b Organic fallback (T7).** On a trigger code for an organic species, run v0.9.0's two-pass
  ETKDG with the same options, record `etkdg_fallback` + reason; for a metal-containing species, the
  node fails `openconf_failed:<code>` naming the reason. Tests: a forced sanitize failure on an
  organic species falls back and records; the same on a metal species fails clearly.
- **PM7 (minima part):** run the CPU suite after the flip; classify each failure: (a) tests ETKDG
  itself → `sampler: etkdg`; (b) a historical per-release E2E record → `sampler: etkdg` test-side;
  (c) default behaviour → re-pin, listed for TJ's Phase 3 row. The list goes in the proof.

#### Slice 03 — frozen atoms, openconf TS default, caps

- **R2 Frozen atoms (TJ Q-O5).** For a TS template bound to a seed: (1) active atoms = every
  forming-bond atom ∪ `constrained_core`; (2) face closure = c, p, a, b of every defined forming-bond
  end as `forming_bond_configuration` uses them; (3) declared `selectivity_atoms`. Each atom recorded
  once with all its reasons (`active`, `face_closure`, `selectivity`).
- **R3 Schema, validation, use.** `MolecularState.active_atom_indices` stays the gate's active core
  (ADR-0035/0047; `run_plan.py:380` unchanged). New `TSTemplateBinding.selectivity_atoms:
  list[NonNegativeInt] = []`, omitted from the dump while empty (as `_omit_default_rings` does).
  `BoundTSTemplate` gains `frozen_indices` beside `core_indices` (`run_plan.py:137, 390`). Validation at
  bind: `selectivity_atom_out_of_range`, `selectivity_atom_duplicate`, `frozen_atoms_cover_all`.
  Recorded: `FrozenAtoms` (indices + reasons) per TS node in the scheduler record and RunData v1
  (additive) and the bundle's TS table. **Used** (the exact call sites at `2f7b09c`):
  `scheduler.py:1055` (passes the template's set into the ensemble), `ts_ensemble.py:565`
  (`sample_ts_conformers`), `ts_ensemble.py:569` (`_PreRelax`, frozen in `constrained_preopt` and
  `relax_constrained_core` at `:397`), and the run-plan graft path through `run_plan.py:732`
  (`constrained_core=list(inputs.core_indices)` — the graft keeps writing the core; the frozen set is
  recomputed at bind). The sampler's core reset resets the frozen atoms. EnumerationPlan templates get
  parts 1 + 2 (DISCREPANCIES follow-on for a declared field). Frozen atoms are never applied in P-RFO
  (L-c). Lore: proposed at compile (§5 PROPOSED lore).
- **R7 TS sampler default (TJ Q-T2 B).** `TSEnsembleOptions` gains the same flat keys with `sampler:
  Literal["openconf","etkdg"] = "openconf"` and `openconf_torsion_supplement` (R5a, default `diene_v1`,
  recorded on the result), all omitted at defaults; plan-wide via `ensemble_options`
  (H-2). Under `openconf`, `sample_ts_conformers` builds one mol of the whole seed with R1c's builder
  (perceived graph without forming bonds), calls `search_from_pose` with the frozen atoms and names
  samples `openconf:<k>`. **No perturbations and no ETKDG embeds:** `n_embed`, `n_perturb` and
  `perturb_sigma_angstrom` are unused under openconf, stay in the options (dumps unchanged), and drive
  only the ETKDG path and the T7 fallback (v0.9.0's per-fragment ETKDG + perturbations, exactly). A
  unit test shows an openconf ensemble has no `perturb:`/`fragment_embed:` source. Then unchanged: core
  reset (now the frozen set), pre-dedup, pre-relax, P-RFO, gates, connectivity, face check (ADR-0042),
  merge (ADR-0044). `TSEnsembleResult` gains `sampler_used` / `sampler_fallback_reason` as R4c. The
  byte-equality test covers `TSEnsembleOptions` dumps. The TS default preset is chosen by **PM1** (the
  first task): all 7 presets on proline_N's seed `N_Anti_12` with the R2 frozen atoms, windows 10 and
  100; pick the preset with the most distinct samples whose frozen drift is 0 and faces kept, ties to
  the smaller wall; record the table.
- **R8 Record.** Per sample `ff_energy_kcal_mol`; per ensemble `generated_before_truncation`. For
  metal seeds, the default `openconf_max_out` is `pool_max`; an explicit `openconf_max_out` in a plan
  wins (M-e), and the record flags `truncated_by_ff_energy` when `generated_before_truncation` exceeds
  it (M-2).
- **R9** ADR amend of ADR-0043 proposed at compile.
- **R10 Failures, caps, metal dedup.** Organic TS: T7 fallback to v0.9.0's per-fragment ETKDG,
  recorded. Metal TS: `stopped:openconf_failed:<code>`. `ConformerInputError` at the
  automorphism cap (`thermo/_geometry.py` `automorphisms`, which already raises at `max_automorphisms`)
  becomes the recorded per-node outcome `dedup_capped`; the plan continues. For metal-containing
  inputs, automorphisms come from the H-suppressed graph and RMSD is heavy-atom only, recorded
  (T10). Unit tests at about 100 atoms (a synthetic methyl-rich phosphine complex). Offline
  **proline_N test**: `N_Anti_12` with the R2 frozen atoms gives ≥ 1 **distinct** `openconf:` sample
  (after pre-dedup against the seed), faces kept, frozen atoms byte-equal.
- **R10c Donor–metal bonds (T18, slice 01 audit F4).** `build_openconf_mol` adds a metal bond as
  DATIVE (ligand atom → metal) when the ligand atom is closed-shell in its ligand-only determination,
  and as SINGLE otherwise. Connectivity is unchanged (the same pairs; §6). Tests on the Cu TS: 0
  radical electrons on every P; P0/P1→Cu78 and C80/C81→Cu78 dative; Cu78–H79 single; R1c's
  planarity and frozen-atom tests still pass. The slice 01 tests that pin the build (radical count,
  sample count) are re-pinned here, before and after in the proof. If sanitize, planarity or sampling
  fails, stop and report; there is no silent fallback to (b). GW-1 species (slice 04) use the same
  builder.
- **PM2 (T17):** the Cu TS `search_from_pose` (with R1c's build and R10c) is byte-equal within each
  numpy fork (two calls), and equal across the 2.4.6 and 2.5.5 forks within 1e-6 Å per coordinate.
  The proof records the measured max |Δ|.
- **PM7 (TS part):** as slice 02's, for TS/graft tests.

#### Slice 04 — metal species, capped σ, Cu plans and recipe, tier delta

- **R11 GW-1** (v0.10.3 amendment 1 §3, no perception change). `SpeciesBinding.identity:
  Literal["smiles","perceived_graph"] = "smiles"`, omitted at default. Graph key `graph:<sha256-12>`
  from `perceive_bonds`. Seed check by isomorphism (`seed_graph_mismatch`). σ from bonds; g = 1. A
  metal under `identity: smiles` is refused (`metal_requires_perceived_graph`). `perceived_graph` needs
  ≥ 1 seed; openconf searches from the first seed with R1c's build (TM moves via its
  `transition_metal`-capable presets; the input seed kept); `sampler: etkdg` on it is refused
  (`etkdg_needs_smiles`). Topology record-only for metal species (`topology_policy: report`, flipped
  pairs listed; M-3). Metal dedup per T10. ADR proposed at compile.
- **R12 Capped σ.** σ at the cap is 1, recorded `provisional` with the reason; thermo proceeds;
  `provisional` propagates to every ΔG/ΔG‡/ΔΔG‡ row that uses it (L-a). Tested at ≥ 95 atoms.
- **R13 Tier delta and Tier 1 (TJ Q-T1b A).** Every Tier 1–5 plan file unchanged (their `plan_sha256`
  too); they run openconf with the default `diene_v1` supplement. Tier 1's class row in
  `tests/e2e/five_tier.py` is **unchanged**: both diene classes stay gated on the openconf default. The
  v0.5.0 test `tests/e2e/test_e2e5_tier1_dimethoxybutadiene.py` is classified by PM7 like any other.
  The harness gains a **reported** row `t1_scis_supplement` (R16b). The five-tier harness gains a
  `delta` step: per tier × engine, `tier_delta.json`
  lists each assertion row's v0.9.0 value and outcome (from the promoted `tests/fixtures/v0.9.0/`) beside
  v0.10.0's, plus member counts by origin and `sampler_used` per node. Candidates are never read.
- **R13b TS review step (T16, TJ Q-C8 A).** The five-tier harness gains a `ts_review` step. It is
  callable on any run's record and store, so it also covers the Cu plans, and it uses CPU only (no
  engine). For every gated TS (each TS ensemble member that passed the TS gates, under the id the
  bundle uses), it reads the stored frequency payload through the record's `frequency_key`. It runs
  `normal_modes`, displaces ±0.05 Å (max-atom) along the normalised imaginary mode, and writes
  `ts_review.json` plus, per TS, `<ts_id>.xyz` and `<ts_id>.mode.json` (geometry, every frequency, the
  imaginary mode's vector) into the run's output directory. Each `ts_review.json` row holds: the id;
  the imaginary frequency in cm⁻¹ (the count of modes below −20 cm⁻¹ too); and pairs as (i, j, 0-based,
  elements, d at the TS, d₊, d₋). The pairs are the template's forming bonds, the template's breaking
  bonds if any, and the 3 other pairs within 3.0 Å with the largest |d₊ − d₋|. It also holds the xyz
  and mode paths relative to the run directory, the identity rule that accepted the TS
  (`identity_rule` and its moved H pairs, R22, replan 2), and empty `tj_verdict` / `tj_note` fields. A TS
  without a stored Hessian is listed with `mode_unavailable`, never skipped. It is tested offline on
  fake-engine records (a fake Hessian with one known negative mode). Slices 05 and 06 run it after
  each run, before the candidates commit.
- **R14 Cu TS plans (M-9; replanned by T15, TJ Q-P4 A).** **PM4a** (closed): it ran one UMA
  frequency on the as-given eSEN structure (1 imaginary mode, −783.57 cm⁻¹). The old rule (displace
  ±0.05 Å and take the pairs bonded at exactly one end) found 0 pairs, so PM4a stopped and reported,
  and TJ ruled. **Forming bonds = H79–C81 and Cu78–C80** (0-based in
  `tests/e2e/data/openconf_cu/hydrocupration_ts.xyz`), named from the chemistry. Slice 04 checks them
  offline against the committed xyz: elements Cu, H, C, C at 78–81; both pairs within 3.0 Å; H79–C81
  is not perceived as bonded at the TS; C80–C81 is bonded. It cites PM4a's mode evidence (T15),
  copied into the mission NOTES: largest mover H79, moving along H79→C81 (cos 0.984). TS-only plans `tests/e2e/data/openconf_cu/cu_ts.{gfn2,uma}.plan.yaml`
  (`reactant_node_ids: []`; **PM8** shows a TS-only plan runs end to end on the fake engine at this
  slice's base, else the slice fixes it and says so): the TS node's own seed search re-locates the
  structure; `constrained_core` = Cu78, H79, C80, C81 (Cu + the forming-bond atoms);
  `selectivity_atoms: []`. Under TJ's Q-O5, ligand atoms that a source names as controlling facial
  selectivity are frozen too, but no source names any for this openconf reproducibility example, so the
  list is empty by that rule and not by omission. `topology_policy: report`; explicit
  `openconf_max_out` (PM5).
  - **Replan 4 (slice 04 finding; lead ruling under TJ Q-O4 B and Q-T2 B).** At the TS default preset
    `rapid` (PM1), openconf gives 0 samples on the 95-atom Cu TS, while `transition_metal` gives 36.
    The ensemble would be the seed alone, which defeats Q-O4 B (openconf's own Cu TS as a
    reproducibility example) and Q-T2 B (TS = openconf samples).
  - Both plans therefore set `openconf_preset: transition_metal` explicitly, with `openconf_max_out`
    **4 (uma)** and **1 (gfn2)**. The sizing is in NOTES, PM5 Cu rows: each Cu TS job's timeout stays
    within slice 05's largest existing timeout, 3960 s.
  - Slice 05 step 0 edits the plans and re-pins their sha256s. The code default stays `rapid`; a
    metal-aware default is out of scope (§3).
- **R14b Cu minimum recipe (Q-R1 B, T9; reactant side replanned by T15), code + offline test.** After
  the UMA re-location (slice 05): take the located TS's UMA imaginary mode; the **reactant side** is
  the displaced end at which H79–C81 is longer (H stays on Cu: PM4a's "minus" end), defined by that
  bond and not by R14's old two-end rule; displace 0.10 Å (max-atom) toward it; run
  eta's unconstrained `geometry_opt` on UMA; then `frequency`: 0 imaginary modes required, and the
  optimised geometry's `perceive_bonds` graph must equal the reactant-side displaced graph, else
  stop-and-report. The result seeds an `identity: perceived_graph` species (its own graph), searched by
  openconf (R1c) on UMA only. Provenance: "derived from openconf's Rowan example; no paper". A novel
  output → Phase 3. Tested offline on the fake engine.
- **PM5 (offline part):** openconf vs v0.9.0 ETKDG pool sizes for every Tier 1–5 species and TS
  template (CPU), plus each heavy command's projected wall. **The Tier 1–5 plans run at the preset's
  default `openconf_max_out`** (they stay byte-unchanged, R13). Only if PM5 projects that a Tier job
  would not fit its slot does slice 04 add an explicit `openconf_max_out` to that plan; that plan's
  `plan_sha256` change is listed for TJ. The Cu plans are new and always carry an explicit value. PM5
  also sets each heavy command's `timeout` = 2 × its projected wall (recorded in NOTES; the lead
  confirms before slice 05). **T19:** every projected wall counts openconf's second seeded search
  (`generated_before_truncation`, run whenever a cut is possible, up to 2× openconf's wall), and the
  table says per command whether a cut is possible.

#### Slice 08 — H-relabel identity (replan 2; TJ Q-C10 B; builds after 03, before 04)

- **R22 Identity allows H relabelling (T20).** `same_chemistry` is one deterministic rule. It
  replaces the by-index pair comparison at `connectivity_changed`, `bond_changed:pre_relax`,
  `bond_changed:ts` and `seed:bond_changed:ts`, and in `audit_structure` (ADR-0074, amended by lore
  item 8). `exact` is checked first, so nothing that passes today can fail.
  - An `h_relabel` acceptance permutes the sample's coordinates to the reference's H labels before
    the face, orientation, RMSD-to-seed and merge steps. No engine input is permuted.
  - `identity_rule` and the moved pairs are recorded on members, merges, the seed check, RunData
    (`accepted_h_relabel`) and the bundle, all omitted at their defaults.
  - Offline fixtures: 11 v0.9.0 Tier 5 UMA TS geometries (`tests/data/ts_h_relabel/`, copied from
    the planning `ts_inventory_v2.json`, never from candidates). Tests reproduce PM11.
  - Slice 04's `ts_review` row and slice 06's TS table show the rule. Slice 05 reports R17's counts
    split by `identity_rule`.
- **R22b The template-fallback pre-relax check (replan 3; slice 08 audit; lead routing under TJ
  Q-C10 B).** R22's list left out `run_ts_with_fallback`'s `seed:bond_changed:pre_relax`, which stayed
  exact-only although the Intent covers every TS identity comparison. Slice 05 extends `same_chemistry`
  to it as an offline step 0, before its heavy runs, with the same protected set (forming atoms ∪ core),
  admit-only, recorded on `FallbackAttempt` (omitted at defaults). An accepted pre-relaxed start is
  relabelled to the template's labels before the face check and is the ensemble's seed start: the one
  permuted engine input (T20). Everything downstream indexes atoms by template label, and the template
  fell through before, so no existing key changes. The same step adds the missing test for the relabel
  before `refine.py`'s refined face (mutant M7).

#### Slice 09 — forming H–C window, Cu TS on UMA, Cu minimum (replan 5; TJ Q-HC1 A; after 05, before 06)

- **R23 The forming H–C window (T21, PM12).** `FORMING_DISTANCE_WINDOWS_ANGSTROM` gains
  `("C", "H"): (1.2, 1.9)`, which applies to every forming H–C bond.
  - It is tested as v0.9.0 slice 08 tested C–N/C–O: pinned values, envelope, containment by the
    committed Cu TS reference (1.667 Å), lookup in both orders, and the recorded window and source.
  - A census of every committed forming bond shows H–C only in the two Cu TS plans. Any other is
    stop-and-report.
  - Mutation pins W1–W4. ADR-0086 (PROPOSED, lore item 9) amends ADR-0077.
  - PM12 is the check against TJ's 83 good TSs. It is done, and found no outlier.
- **R23b The gate diagnosis in the repository (slice 05 audit finding 1).** `tests/e2e/gate_diagnosis.py`
  re-runs `validate_transition_state` on the frequency row that a run's gate judged, and writes
  `gate_diagnosis.json`. This replaces slice 05's out-of-repository scratch script.
  - It has a unit test and mutation pins D1–D2.
  - On slice 05's kept stores, it reproduces the committed `cu_ts.uma.failed_gate` without the H–C
    entry and passes with it.
- **R15 (2) UMA and (3), moved here.** After the offline commit: the Cu TS on UMA with the committed
  plan, exactly as pinned (`transition_metal`, max_out 4, timeout 3740 s). If it is located, the Cu
  minimum by R14b, then its openconf species search, and `cu_min.uma.plan.yaml` is pinned. Not located
  is stop-and-report (PM4b). The Cu GFN2 and Tier 5 results from slice 05 stand and are not rerun.
- **Candidates.** Seats are denied on `tests/candidate_outputs/`.
  - Runs go to scratch, and the hand-back gives the operator copy commands, `git rm` lines for the
    replaced files of slice 05's failed `cu_ts.uma` set, a sha256 MANIFEST and the commit message
    (slice 05's route).
  - The builder verifies the operator's commit by sha256.
  - `ACCEPTANCE_RESULT.json` changes only in the Cu UMA and Cu minimum rows.
  - The Cu UMA TS's confirm/reject line (T16) and the H–C window check go into slice 09's Phase 3
    part for TJ's page.

#### Slices 05–06 — heavy reruns (SR-2)

- **R15 Run order.** Slice 05: (1) Tier 5 GFN2 then UMA — the proline_N result goes to the lead as
  soon as it exists; (2) **PM4b**: the Cu TS GFN2 then UMA (re-location + ensemble); (3) the Cu minimum
  (R14b) on UMA. **Replan 5:** slice 05 ran (1) and the GFN2 half of (2). The UMA Cu TS failed only on
  the H–C window, so the UMA half of (2) and all of (3) moved to slice 09, after R23's window (lead
  ruling). Slice 06: (4) Tiers 1–4 GFN2; (5) Tiers 1–4 UMA. Nothing is descoped (TJ Q-T3 B).
  Every command runs the plan's `openconf_max_out` as PM5 left it and PM5's `timeout`. Each run's
  `tier_delta.json` is written beside its candidates and committed with them (ADR-0027, candidates
  alone). Before that commit, the slice derives its Phase 3 row part and acceptance rows from its own
  scratch outputs (the v0.9.0 precedent), because SR-3 forbids reading committed candidates later.
  Slice 06 takes slice 05's part from slice 05's proof and `ACCEPTANCE_RESULT.json`. A cap kill is
  stop-and-report.
- **Acceptance record.** A new `tests/e2e/acceptance_record_v0100.py` (written in slice 05, extended in
  slice 06, as v0.9.0's `acceptance_record_v090.py` was) writes `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`
  fail-closed. TJ's Phase 3 answer is a done-condition recorded by slice 07, not a field the generator
  invents.
- **R16 Gates.** Gated: determinism (R1); frozen atoms byte-equal before the reset; each Tier row's
  gate exactly as v0.9.0 defines it on the new default, Tier 1's both-classes row included (TJ
  Q-T1b A) — a pass that becomes a fail is a finding for TJ, never a tuned window. One such finding
  has been ruled: TJ Topology-R7 (replan 7) judges `ts_topology_records_allowed_forming` over the
  existing `ts_sample` audits (at least one in the tier × engine) and reports seed-only TS nodes by
  name, never failing them (slice 13, R35). The Cu TS
  re-locates on UMA with one imaginary mode and passes the TS gates (else stop-and-report). Reported:
  every v0.9.0 → v0.10.0 change, the walls, member counts by origin, `sampler_used`, TS ensemble sizes
  per template (Q-T2 B).
- **R16b Tier 1 supplement row (reported, never gated; TJ Q-T1b A).** Slice 06 records, for Tier 1's
  species, the openconf s-cis / total counts with `diene_v1` and with `none` at the default preset and
  window, `random_seed` 42 (PM10's) (a CPU step in the harness, no engine), plus the s-cis count among
  the engine-optimised members of each Tier 1 run. PM10's numbers and cause sit beside it. The row is on
  TJ's page and in the verdict's CHANGELOG notes.
- **R17 proline_N (Q-O6 C, H-D).** In Tier 5 on UMA and GFN2: (a) `openconf:` samples; (b) **distinct,
  unmerged** `openconf:` members that pass the unchanged gates on the seed's face; (b′) the merged
  count, reported separately; (c) whether the proline O/N gap becomes computable; (d) PM1's per-preset
  counts. `ACCEPTANCE_RESULT.json` row `proline_n_openconf` = `handled` iff (b) ≥ 1 on UMA. Slice 05
  measured **not handled**; TJ then dropped pinned-bounds outright (CREST Q6 A, replan 6), so the old
  "a TJ row asks where" branch is closed and the v0.10.2 slot is empty. The numbers inform slice 12.
- **R18 Phase 3.** One TJ row (the advisor builds the page): every changed fixture (Tier candidates
  vs v0.9.0, PM7's re-pins, the `diene_v1` supplement and R16b's row, every TS ensemble and
  selectivity change from Q-T2 B), the Cu TS and Cu minimum candidates, the frozen-atom design (with
  L-c's sentence), and **the TS confirm/reject table (T16, TJ Q-C8 A)**: one line per gated TS of
  every tier × engine and of the Cu TS, from R13b's `ts_review.json` rows. Slice 05's lines come from
  its proof and slice 06's from its own scratch outputs. The TJ verdict column is left empty for the
  advisor's page. The row also lists **the seed-only TS nodes** per tier × engine and run, each as
  "`<node>`: seed only, no sample record", with the Tier 3/4 topology statuses before and after TJ
  Topology-R7. Slice 13 supplies this block (R35); it is appended like slice 12's (R32), and the page
  waits for both. Only TJ promotes to
  `tests/fixtures/v0.10.0/`. v0.9.0's fixtures stay as v0.9.0's record.

#### Slice 07 — tutorial, docs, verdict

- **R19 Citations.** openconf as software: Wagen, C. openconf (Rowan), version 0.0.21,
  github.com/rowansci/openconf, commit `fdc1af5`, MIT; no paper. Guba, Meyder, Rarey, Hert, *J. Chem.
  Inf. Model.* **2016**, *56*, 1–5, DOI `10.1021/acs.jcim.5b00522`. Halgren, *J. Comput. Chem.*
  **1999**, *20*, 720–729, DOI `10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`. Re-cited
  in the tutorial: Riniker & Landrum 2015, Halgren 1996, Rappé 1992, Cheong & Houk 2004, with the DOIs
  README `### References` already carries (re-checked on Crossref). The Cu TS
  cites no paper (SOURCES says why). Any ΔG cites Grimme 2012 (10.1002/chem.201200497). DOIs verified
  on Crossref before commit.
- **R20 Tutorial** `docs/tutorials/openconf-conformers.md` (GFN2, small `openconf_max_out`): the
  openconf default and `sampler: etkdg`; the recorded fallback; frozen atoms (TJ's definition, worked
  on proline_N; the acid O/H already in the core, L-d); a metal species with `identity:
  perceived_graph`; the Cu TS and Cu minimum; limits: FF energies select openconf's output but are
  never reported or used; the `diene_v1` supplement, why it exists (PM10) and what it does not cover
  (R5a); proline_N's result as measured. An E2E runs its
  GFN2 blocks verbatim, through the SR-2 line (`--ram-mb 4096`). The Cu minimum is UMA-only (R14b):
  the tutorial shows its command and slice 05's recorded result, and that block is marked not run by
  the E2E. Prose may be drafted while slices 05–06 run.
- **R21 Verdict.** 0.10.0; CHANGELOG **Breaking** (Python 3.11 dropped; default search changed;
  results differ from v0.9.0, TS ensembles shrink); CHANGELOG notes with the s-cis finding (the cause was
  one openconf torsion rule, `crystalff_205`, not energy: s-cis sits 1.31 kcal/mol above s-trans under
  MMFF) and the `diene_v1` supplement that restores it; README features, Known issues (s-cis can still
  be missed for conjugated rotors the supplement does not cover, R5a), two roadmap lines after the
  v0.10.x family list (TJ Q-C1 A): **v0.11.0**, TS validation with human verdicts (option C: an
  automatic first pass, TJ's confirm/reject on a page and the CLI, per-case rules from confirmed TSs,
  flagged plus a 5% sample of screening TSs), then the CREST line as R34 rewrites it (replan 6: CREST is
  an opt-in TS sampler in v0.10.0; CREST as a general fallback for all molecules, TJ Q-R2, in a later
  release); DISCREPANCIES; the scrubbed design export of the Draft and both red-team reports to
  `docs/prd/v0.10.0/design/`, made from the archive paths in this mission's NOTES (the lead names
  them; the export is the one sanctioned read of those three files, as in v0.9.0).

#### Slice 10 — CREST provisioning, options and cache (replan 6; offline + one CPU E2E)

- **R24 Options (TJ CREST Q1 A, Q4 A; ADR-0081; T22; H-3, L-4, L-11).** `TSEnsembleOptions`
  (`selectivity_models.py:196`) gains `sampler: "crest"` as a value and `crest_method:
  Literal["gfnff","gfn2"] = "gfnff"`, nothing else. Omitted from dumps at its default; `_TS_ADDED_KEYS`
  (`:120`) gains it; the byte-equality test stays green with no `plan_sha256` moving. `_check_sampler`
  (`:247`) becomes a match on the sampler, one test per sampler × foreign key, one rule
  (`model_fields_set` and not None): `crest_option_without_crest`, `openconf_option_with_crest` (beside
  the existing `openconf_option_with_etkdg`); under `crest`, openconf's seed and pool checks do not
  run. `ts_crest_settings(options, metal)` is pure, mirrors `ts_openconf_settings` (`ts_sampler.py:413`)
  and returns the effective method. T4 holds: `sampler` never enters stage options.
- **R25 The external binary (TJ CREST Q5 A; T27, T29, T31; L-2, L-8, L-9, L-10).**
  `conformers/crest_sampler.py` mirrors `engines/xtb_subprocess.resolve_binary` (`:51`): `binary=` →
  `$ETA_RXNCAT_CREST` → `crest` on PATH; `PROVISION_HINT` names the asset
  `crest-gnu-12-ubuntu-latest.tar.xz` of the v3.0.2 release, its sha256 and the install path
  `~/.local/share/eta-rxncat/crest/3.0.2/`. `parse_crest_version` reads `crest --version`; anything but
  3.0.2 is `crest_version_mismatch`. Run: `subprocess.run` without a shell, `start_new_session=True`,
  `os.killpg` on timeout, a fresh temp dir under `TMPDIR` removed in `finally`; argv `crest seed.xyz
  --gfnff|--gfn2 --cinp constr.inp --subrmsd --chrg <c> --uhf <mult−1> -T <threads>`; environment
  `OMP_NUM_THREADS`, `OMP_STACKSIZE=500M`, the child's stack limit raised (tested); runtime threads
  (default 8, `ETA_RXNCAT_CREST_THREADS`), timeout (default 1800 s, `ETA_RXNCAT_CREST_TIMEOUT_S`) and
  memory cap (T31), all recorded, none keyed. **Writer:** `$fix`/`atoms:` the frozen atoms 1-based,
  `$metadyn`/`atoms:` the complement, compressed to ranges, and **every `atoms:` line has at least two
  comma-separated items** (`8-13` → `8-12,13`; v3.0.2 crashes on a single range, PM13); tests for a
  single range, a single atom and a contiguous whole-mobile list. **Parser:** `crest_conformers.xyz` in
  CREST's order; element sequence must equal the seed's, else `atom_order_changed`; energies kept as
  `energies_hartree`. **Marker `crest`:** deselected by default like `xtb`; under
  `ETA_RXNCAT_ACCEPTANCE=1` the CREST E2E fails when `ETA_RXNCAT_CREST` is unset, whatever PATH holds.
  **Licence:** one `docs/licence-inventory.md` row from PLAN §3's table (CREST LGPL-3.0-or-later; tblite,
  gfnff, gfn0, lwoniom, dftd4 v3.4.0, s-dftd3 v0.7.0 LGPL-3.0; toml-f MIT/Apache-2.0; mctc-lib v0.3.1,
  multicharge v0.2.0 Apache-2.0; OpenBLAS BSD-3-Clause; no MKL), plus the GCC 12.3 runtime (GPL-3.0 with
  the Runtime Library Exception) and glibc (LGPL-2.1-or-later), read at source and quoted in the proof.
  These govern distribution of the binary, not running it; only a text that restricts *running* it as
  a separate process is stop-and-report. `test_package.py` asserts nothing in `src/` imports or vendors
  CREST. **L-10:** two GFN-FF runs at `-T 1` on the proline_N seed, reported (identical or not).
- **R26 Cache (lead CREST-Q4; T24; lore item 11).** `StageKind` (`core/models.py:16`) gains
  `"ts_conformer_search"` (appended; the pinned test `tests/unit/core/test_ts_models.py:181–191` is
  amended, never reordered). `EngineTag` is unchanged. Key: `build_stage_key(seed_final,
  _with_kind(engine.stage, "ts_conformer_search", options), engine.identity)` with `frozen_atom_indices`
  = the frozen set, ascending, and `options` = {`crest.version`, `crest.binary_sha256`, `crest.method`,
  `crest.cinp_sha256`, `crest.impl`: 1}. Payload: the **raw** block (coordinates in eta's atom order,
  CREST's order, `energies_hartree`), the `--cinp` text, argv with the binary as `crest` and relative
  names, the original wall, `n_crest_conformers`, the runtime threads. A hit runs no search (the
  binary still resolves; its sha is in the key). A failed run writes no row. Tests use a **fake
  binary** (writes a recorded `crest_conformers.xyz`, honours `--version`, can exit non-zero, time out,
  fork a child, or emit a wrong element order, and counts its search calls): a miss runs once and
  stores; a second call hits without a search; a changed frozen set, method, binary sha or impl
  misses; changed threads or timeout hit; a failure stores nothing; a timeout kills the process group.
- **Fixtures (lead R6-M6; mechanism inputs only).** `tests/data/crest/`: the three PM13
  `crest_conformers.xyz` files (proline_N GFN-FF, Cu TS GFN-FF, loose proline_N) and the seeds they need
  (proline_N UMA, Cu TS GFN2), each copied from the probe scratch and matched by sha256, never from
  `tests/candidate_outputs/`. `SOURCES.md` names CREST 3.0.2 (commit `af7eb99`), the argv, the frozen
  list, each full sha256, and says "unreviewed slice 05 output, a mechanism input, not a fixture of
  record". No dma_O CREST file is committed (its seed is not needed).
- **E2E (marker `crest`, CPU, ~16 s, through the host line, `--ram-mb 4096`).** eta's CREST stage on the
  proline_N seed: exit 0, `$fix` honoured after placement and reset, ≥ 1 conformer. Counts only, no
  exact pins (T24).

#### Slice 11 — CREST wiring (replan 6; offline + the CPU E2E)

- **R27 The `crest` branch (T22, T23; M-1).** In `run_ts_ensemble_detailed`
  (`orchestrator/ts_ensemble.py:625`), under `sampler: crest`, a store-aware `_CrestSearch` gets the raw
  block for `seed_final` and the frozen set from the cache or by running CREST (R26), then passes it to
  `search_ts_samples`. There: `place_and_reset` (R28) → the post-reset check (T32) → the shared tail
  (eta pre-dedup, `min_rmsds` over automorphisms at 0.125 Å, heavy-atom/H-suppressed for metal inputs,
  T10; face per sample; `TSSample` list), sources `crest:<k>` (k = CREST's order). Then unchanged:
  `max_research`, `_PreRelax`, P-RFO, gates, `same_chemistry` (ADR-0085), face check (ADR-0042), merge
  (ADR-0044), window, weights. Organic and metal seeds both run; C-1's per-ligand build is not used.
  The `ts_sampler.py:557` branch (`if used != "openconf"` → ETKDG) becomes an explicit match on the
  sampler; a test runs `search_ts_samples(sampler="crest")` and finds no `openconf:`, `perturb:` or
  `fragment_embed:` source.
- **R28 Placement, reset and the post-reset check (lead CREST-Q5, R6-H1, R6-M6; T26, T32).** One pure
  `place_and_reset(block, seed, frozen) -> (coords, drift)`, called only in the `crest` branch: Kabsch
  fit on the frozen atoms (proper rotation + translation) applied to all atoms; drift = frozen RMSD after
  the fit, before the reset; frozen atoms reset to the seed exactly. Tests pin mechanism only: a
  synthetic rotated + translated structure is recovered to 1e-9 Å; the frozen atoms of every sample are
  byte-equal to the seed (proline_N and Cu fixture replays through the fake binary); the recorded drift
  maximum equals a recomputation; a start with a broken bond and one with a clash are excluded and
  counted. Mutation pins: **P1** the call removed, **P2** the fit removed, **P3** the reset removed,
  **X1** the post-reset check removed (each caught, old and new results in the proof). The Cu graph-kept
  count is **not** pinned here (R30 reports it).
- **R29 Records, bind check, outcomes, review (T27, T30, T31; M-3, L-7).** `TSEnsemble`
  (`ts_ensemble.py:821`) gains, each omitted at None: `sampler_used: "crest"`, `crest_version`,
  `crest_binary_sha256`, `crest_method`, `n_crest_conformers`, `crest_wall_s` (the original run's,
  also on a hit), `crest_cache_hit`, `crest_frozen_drift_max_angstrom`, `crest_excluded_bond_changed`,
  `crest_excluded_clash`, `crest_runtime` (threads, timeout, memory cap). The scheduler record, RunData
  v1 (additive, ADR-0049) and the bundle's TS table carry them. **Bind check:** a sibling of
  `_check_plan` called at `scheduler.py:1567` (before the lock and any engine call; the builder names the
  line it lands on) resolves the binary and version and the temp root when any TS binding's effective
  options say `crest`, and raises `CrestUnavailableError` with its code; `bind_plan` stays pure.
  **Run-time:** a missing binary propagates as that error; a failed search stops the node with
  `seed:crest_failed:<code>`; a test asserts `falls_through(...)` (`ts_fallback.py:83`) is False for each
  code and that no openconf or ETKDG candidates are produced. `dedup_capped` applies unchanged.
  **Review:** `ts_review` rows and the bundle show `crest:<k>`; a `crest_vs_openconf` step (CPU, no
  engine) reads two runs' records and writes `crest_vs_openconf.json` per TS template: members by origin,
  ΔG‡ per member, heavy-atom RMSD of each member to the seed, `identity_rule`, each run's
  Boltzmann-weighted selectivity and the change; a template missing from either run, or stopped, is a
  row with its reason, never dropped. Tested offline on fake-engine records.

#### Slice 12 — CREST heavy runs on UMA (replan 6; SR-2)

- **R30 Reruns (TJ CREST Q3 A; lead R6-M4, R6-M5, R6-H2; T25, T31, T33).**
  - **Step 0 (offline, then commit):** new plan files only, so no committed `plan_sha256` moves:
    `tests/e2e/data/e2e9/t5.crest.uma.plan.yaml` (the committed `t5.uma.plan.yaml` plus `sampler: crest`
    and the `max_research` PM15 sets) and `tests/e2e/data/openconf_cu/cu_ts.crest.uma.plan.yaml` (the
    committed `cu_ts.uma.plan.yaml` plus `sampler: crest`, its `openconf_*` keys removed, `max_research`
    from PM15, starting at 4); per-template splits if T25 needs them. Their sha256s are pinned in
    `PLAN_SHA256_V0100`.
  - **PM15 (CPU, through the line, `--ram-mb 4096`, before any heavy job):** eta's CREST stage on each
    located UMA seed (Tier 5's four TS templates from slice 05's kept store; the Cu TS from slice 09's
    located UMA run, the `seed_final` its record names), each under `/usr/bin/time -v`: CREST wall,
    peak RSS, raw count, starts kept by T32, eta-distinct starts. It sets the memory cap (T31),
    `max_research` and each job's timeout (T25) and reports them; the lead confirms before the first
    heavy job. PM15's rows are scratch and do not seed the heavy run's store.
  - **Heavy jobs** (`--ram-mb` 6144 + cap; `ETA_RXNCAT_CREST` and `ETA_RXNCAT_CREST_MEMORY_MAX_MB` set;
    UMA on `device: cuda`, no `--gpu`; the runtime threads ≤ 8): (1) Tier 5 UMA with CREST; (2) the Cu
    TS UMA with CREST; (3) R31. Each on a copy of its comparison store (T33). Each then runs `ts_review`
    and `crest_vs_openconf` against slice 05's Tier 5 UMA record and slice 09's Cu UMA record, from those
    slices' scratch outputs or proofs, never from candidates. A cap kill, a timeout or a `crest_failed`
    stop is stop-and-report.
  - **Cu not located / failed in slice 09:** the Cu CREST job does not run; stop-and-report to the lead.
  - **Gated:** every kept CREST start's frozen atoms byte-equal to the seed after the reset, its face the
    seed's, and its graph the seed's (T32); each TS gate unchanged from v0.10.0 (a pass that becomes a
    fail is a finding, never tuned); the Cu CREST run's seed equals slice 09's located seed (a cache hit)
    or re-locates.
  - **Reported, never gated:** CREST raw counts, kept starts, the excluded counts, eta-distinct starts,
    members by origin, new distinct members after P-RFO (may be 0), walls vs PM15, cache hit or miss,
    maximum drift, peak RSS, and the Cu count of raw starts that keep the seed graph before and after
    placement + reset (the claim R6-M6 moved here).
  - **Candidates:** runs go to scratch; the hand-back gives the operator copy commands, a sha256 MANIFEST
    and the commit message; the builder verifies the operator's commit by sha256.
    `ACCEPTANCE_RESULT.json` gains `crest_t5_uma`, `crest_cu_ts_uma` and `crest_loose_pucker_diagnostic`
    (reported), written by `acceptance_record_v0100.py` fail-closed; no other row changes.
  - **Audit (M-9):** replays from the builder's kept store, copied and matched by sha; every template
    reports `crest_cache_hit: true` and no search runs.
- **R31 Loose-pucker diagnostic (TJ CREST Q2 A; reported only; L-5).** `tests/e2e/loose_pucker_diagnostic.py`,
  one SR-2 UMA job: (1) proline_N `N_Anti_12`'s located UMA seed from job (1)'s store; (2) eta's CREST
  stage (GFN-FF) with frozen = the forming-bond atoms ∪ the face closure only (R2 parts 1-without-core
  and 2), cached under its own key; (3) `place_and_reset` and the post-reset check on that set (the same
  functions, R28); (4) eta pre-dedup, then classify each distinct start's pucker by the **signs of the
  2nd and 3rd** ring torsions the probe used (seed +23/−39°, other pucker −22/+16°) and take the largest
  heavy-atom RMSD to the seed **among the other-pucker starts**; none → "not reproduced", reported, not a
  failure; (5) pre-relax with that loose set frozen, then the plan's UMA P-RFO and the unchanged gates;
  (6) report located or not, gates, `same_chemistry` vs the seed TS, face, heavy-atom RMSD to the seed
  TS, the three torsions, H4···O11, and the ΔG‡ difference (Grimme 2012 cited). It never enters the
  Tier 5 ensemble, the selectivity or any gate; ADR-0078 is untouched. The selection is unit-tested
  offline on the loose fixture (`641a85b5…`: 5 distinct starts, 2 in the other pucker, the largest at
  0.51 Å heavy-atom).
- **R32 Phase 3 CREST blocks (lead CREST-Q9; R6-ORDER).** One block per TS template (proline_N, dma_O,
  dma_N, dma_N14, Cu TS): openconf members vs CREST members on UMA, each member's ΔG‡ and RMSD to the
  seed, its `ts_review` line (T16) with an empty TJ verdict, the Boltzmann-weighted selectivity change,
  and the CREST raw, kept and distinct counts; R31's row under proline_N. Derived from slice 12's scratch
  before the candidates commit (SR-3) and **appended to slice 06's Phase 3 row**; the advisor's page goes
  to TJ after that.

#### Slice 07, widened by replan 6 (CREST docs)

- **R33 Citations and records.** CREST as software (github.com/crest-lab/crest, v3.0.2, commit
  `af7eb99`, LGPL-3.0-or-later) and two papers, re-verified on Crossref before commit: Pracht, P.; Bohle,
  F.; Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI `10.1039/C9CP06869D`; Pracht,
  P.; Grimme, S.; Bannwarth, C.; Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker,
  T.; Plett, C.; Spicher, S.; Steinbach, P.; Wesołowski, P. A.; Zeller, F. *J. Chem. Phys.* **2024**,
  *160*, 114110, DOI `10.1063/5.0197592` (the binary's primary citation). Both in README `### References`
  and re-cited in the tutorial and the CREST E2E docs (SR-6). GFN-FF and GFN2-xTB are cited only if the
  tutorial names them as methods, DOIs verified first. Pinned-bounds is recorded as dropped (TJ CREST Q6
  A) in the CHANGELOG notes and DISCREPANCIES (DV-05).
- **R34 Tutorial, CHANGELOG, README.** `docs/tutorials/openconf-conformers.md` gains a CREST section:
  provisioning (asset, sha256, `ETA_RXNCAT_CREST`), `sampler: crest` and `crest_method`, why the cache
  exists, the approximate freeze and that eta places, resets and checks every conformer, slice 12's
  measured result, and the loose-pucker finding with TJ's decision to keep his frozen-atom definition.
  Its CREST block shows slice 12's recorded result and is marked not run by the tutorial E2E (UMA-only).
  CHANGELOG `Added`: CREST as an opt-in TS sampler (not Breaking; default unchanged). README features
  gain the opt-in sampler; the roadmap line becomes "CREST opt-in TS sampler in v0.10.0; CREST as a
  general fallback for all molecules (TJ Q-R2) in a later release"; v0.11.0 unchanged.

#### Slice 13 — TS topology row (replan 7, TJ Topology-R7)

- **R35 Topology row over existing audits.** In `tests/e2e/five_tier.py`, one pure scan
  (`ts_topology_scan`) feeds both `obs_ts_topology` and a new reported observer:
  - **Gate.** `ts_topology_records_allowed_forming` (Tiers 3 and 4) passes when every existing
    `ts_sample` audit's allowed changes equal its template's forming bonds, and at least one audit
    exists across the tier × engine's commands.
  - **Seed-only nodes.** A TS node with no audit is reported, not failed, only when the record shows
    it seed-only: it has a unit with an ensemble, and every such unit's `samples` hold only the seed.
    Any other node without an audit still fails, as in v0.9.0.
  - **Unchanged.** The row's id, op, bound, scope and source stay as they are.
  - **Companion row.** A reported `ts_topology_seed_only_nodes` maps each run label to its seed-only
    node ids. It is never gated.
  - **Tests.** Unit tests for all-match, mismatch, seed-only, no-audits-at-all, drawn-but-unaudited
    and seed-failed, with mutation pins. The v0.9.0 digest pin on `obs_ts_topology` is updated
    deliberately.
  - **Re-judge.** All ten tier × engine runs are re-judged offline in a copy of slice 06's scratch
    acceptance root: no engine runs, and the inputs are sha-matched to the MANIFEST.
    - t3.gfn2 and t4.gfn2 are expected to go fail → pass on this row.
    - t3/t4 sets on UMA gain only the companion row.
    - t1, t2 and t5 stay byte-equal.
    - Any other change is stop-and-report.
  - **Outputs.** `ACCEPTANCE_RESULT.json` is regenerated by `acceptance_record_v0100.py`. The four
    t3/t4 candidate sets go to the operator (copy commands, MANIFEST, message; ADR-0027). The Phase 3
    block goes to the lead for slice 06's row (R18).

### Contracts (named once; slices cite by name)

- `ConformerOptions` / `TSEnsembleOptions` new keys: `sampler`, `openconf_preset`, `openconf_max_out`,
  `openconf_pool_max`, `openconf_n_steps`, `openconf_energy_window_kcal_mol`,
  `openconf_torsion_supplement ∈ {diene_v1, none}` (R4, R5a, R7).
- Record fields: `sampler_used ∈ {etkdg, openconf, etkdg_fallback}`, `sampler_fallback_reason`
  (closed T7 code), `torsion_supplement`, `torsion_supplement_sha256`, `generated_before_truncation`, `truncated_by_ff_energy`, `ff_energy_kcal_mol`,
  `rmsd_heavy_atom_only`, `dedup_capped`, σ `provisional` + reason.
- `FrozenAtoms`: `indices: list[int]` ascending; `reasons: dict[int, list[Literal["active",
  "face_closure","selectivity"]]]`.
- Plan fields: `TSTemplateBinding.selectivity_atoms`, `SpeciesBinding.identity`; both omitted at
  defaults.
- Codes: T7's trigger list; `openconf_version_mismatch`; `openconf_torsion_supplement_mismatch`;
  `openconf_option_with_etkdg`;
  `openconf_seed_not_positive`; `openconf_max_out_exceeds_pool`; `openconf_failed:<code>`;
  `selectivity_atom_out_of_range`; `selectivity_atom_duplicate`; `frozen_atoms_cover_all`;
  `seed_graph_mismatch`; `metal_requires_perceived_graph`; `etkdg_needs_smiles`.
- Sample sources: `openconf:<k>` (openconf path); `fragment_embed:<k>`, `perturb:<k>` (ETKDG path and
  its fallback only); `seed`.
- Metal predicate (T7): any atom with Z in 21–30, 39–48, 57–80, 89–112.
- **Replan 6 (CREST):** `TSEnsembleOptions.sampler ∈ {openconf, etkdg, crest}`; `crest_method ∈ {gfnff,
  gfn2}` (omitted at default); `sampler_used` gains `crest`; `TSEnsemble` fields `crest_version`,
  `crest_binary_sha256`, `crest_method`, `n_crest_conformers`, `crest_wall_s`, `crest_cache_hit`,
  `crest_frozen_drift_max_angstrom`, `crest_excluded_bond_changed`, `crest_excluded_clash`,
  `crest_runtime`; `StageKind` gains `ts_conformer_search` (`EngineTag` unchanged); codes
  `crest_binary_unavailable`, `crest_version_mismatch`, `crest_tmpdir_on_tmpfs` (raised as
  `CrestUnavailableError`), `crest_option_without_crest`, `openconf_option_with_crest`,
  `seed:crest_failed:{exit_<n>|timeout|no_output|parse|atom_order_changed}`; sample source `crest:<k>`;
  environment `ETA_RXNCAT_CREST`, `ETA_RXNCAT_CREST_THREADS`, `ETA_RXNCAT_CREST_TIMEOUT_S`,
  `ETA_RXNCAT_CREST_MEMORY_MAX_MB`; pytest marker `crest`; external program CREST 3.0.2 (LGPL-3.0,
  user-provisioned, opt-in).

### Measurements

| Id | Question | Where | Status |
|---|---|---|---|
| PM1 | proline_N, all 7 presets, windows 10/100 → TS preset | slice 03 Task 1 (CPU seconds) | red team measured 3 presets (1–4 samples, sanitize OK); stop-and-report gate satisfied |
| PM2 | TM determinism across numpy forks (Cu TS) | slice 03 | organic case done (L-3); replanned by T17 (slice 01 audit measured 1.1e-9 Å across forks): byte-equal within a fork, 1e-6 Å across |
| PM3 | Cu TS build, samples, ring planarity, automorphisms | slice 01 (R1c test) | red team: 6144 / 128 automorphisms; C-1 numbers |
| PM4a | UMA frequency on the eSEN Cu TS → forming bonds | heavy, lead-dispatched (ran 2026-12-03, 32 s in its slot) | **closed**: 1 imaginary mode (−783.57 cm⁻¹); the ±0.05 Å rule gave 0 pairs → stopped and reported; TJ Q-P4 A named the pairs (T15). Slice 04 copies the record into NOTES |
| PM4b | Cu TS re-location on GFN2/UMA + walls | slice 05 (GFN2); slice 09 (UMA, replan 5) | GFN2 located (slice 05). UMA failed only on H79–C81 1.578 Å < 1.90 Å and reruns in slice 09 under R23; stop-and-report |
| PM5 | pool sizes (offline) → `openconf_max_out`; walls (with T19's second search) | slice 04 (offline); first jobs of 05/06 record walls | open |
| PM6 | `uv lock` diff | slice 01 | open; stop-and-report on a 3.12 version move |
| PM7 | which tests pin default outputs | slices 02, 03 | open |
| PM8 | TS-only plan end to end on the fake engine | slice 04 | open |
| PM9 | OMol25/eSEN model terms | slice 01 | open; stop-and-report if restrictive |
| PM10 | Tier 1 s-cis vs openconf window, all presets; cause | resolve, before compile | **done** (§ TJ's answers): 0 at every window; cause is torsion rule `crystalff_205`; a widened rule recovers it |
| PM11 | T20's rule on TJ's 11 v0.9.0 Tier 5 UMA verdicts (v2) | resolve, replan 2 (CPU only, eta `b42f3f8`, `perceive_bonds`, automorphism RMSD, face descriptor) | **done**: 11/11 agree. Accepted: O_13 s2, s6, s10 (`h_relabel`) and s7, N_Anti_12 s8 (`exact`). Rejected: O_13 s4 and N_Anti_12 s3 (`h_count_differs`), O_13 s8 and N_Anti_12 s4, s7, s9 (`heavy_bonds_differ`). RMSD to s7 after/before relabelling: s2 0.0/0.72 Å, s10 4e-5/0.86 Å (merge at 0.125 only after relabelling), s6 1.875 Å (a new member); faces equal. Slice 08's tests re-derive it |
| PM12 | TJ Q-HC1 A's H–C window 1.2–1.9 Å against TJ's 83 good TSs (v3 verdicts and inventory) | architect (planning check) + resolve, replan 5 (CPU only) | **done**, no outlier (NOTES "H–C window check (replan 5)"). 7 good TSs list a forming H–C bond, at 1.2695–1.4351 Å, all inside. The Cu TS is 1.667 / 1.578 / 1.520 Å (eSEN seed / UMA / GFN2). The 9 good TSs with no listed bonds are 3 Diels–Alder, the Cu TS and 5 TS5RR/TS5SS: they form C3–C71 (2.18–2.37 Å, and it dominates the mode in the 3 that store one), and the relay H86 moves between O69 and N85, so no H–C. The one H–C outside is a TJ "bad" (2.07 Å) |

| PM13 | Probe P0: CREST 3.0.2 on UMA proline_N, UMA dma_O and the GFN2 Cu TS under slice 03's frozen atoms: distinct starts, freeze drift, the parser bug, run-to-run, GFN-FF vs GFN2, the loose arm | architect, 2026-12-04, CPU through the host line, `--ram-mb 4096`, `-T 8` | **done**: organic 0 starts distinct at 0.25 Å heavy (all within 0.14–0.26 Å of the seed); Cu 17 distinct at 0.125 Å, 4 at 0.5 Å heavy, 170 s; drift up to 0.27 Å, rotated frame; single-range `atoms:` crash; 38 vs 44 conformers run-to-run; the loose arm finds the other pucker |
| PM14 | Probe P0a: pinned-bounds ETKDG on the UMA proline_N seed | architect, 2026-12-04, CPU | **done**: 10/10 embedded, 4/10 keep the graph after reset, 3 distinct; TJ CREST Q6 A dropped pinned-bounds |
| PM15 | CREST on each located UMA seed (Tier 5 × 4, Cu): wall, peak RSS, kept and eta-distinct starts → memory cap, `max_research`, timeouts ≤ 3960 s | slice 12 step 0, CPU through the line | open; the lead confirms the cap and timeouts (R6-M5, R6-H2) |

Resolve ran PM10 only (TJ's Q-T1 B request). PM1/PM2/PM3's stop-and-report facts are already in the
red team's measurements, and the rest need this mission's code or a heavy slot. PM10's scripts and
output stay in resolve's scratch (not committed).

### Blast radius (measured: `hyper_ledger.py impact --files` at `2f7b09c`)

Files: `conformers/{options,ts_sampler,generate}.py`, `core/{selectivity_models,run_plan_models}.py`,
`orchestrator/{species,ts_ensemble,run_plan,scheduler,ts_fallback}.py`, `mapping/relax.py`,
`thermo/_geometry.py`, `review/run_data.py`, `pyproject.toml`. Nodes touched: cli, conformers, core,
mapping, review, scaffold, scheduler, selectivity, species_runner, thermo. Blast radius adds:
energetic_span, engines, enumerator, integration, optimize, reporting, store, topology_audit. New
planned node: `eta_rxncat_openconf_sampler` (slice 01). No unmapped file.

**Replan 6 (architect, `hyper_ledger.py impact --files` at `8e2aa4c`, plus the red team's L-6):**
`conformers/ts_sampler.py`, `core/{selectivity_models,models}.py`,
`orchestrator/{ts_ensemble,run_plan,scheduler}.py`, `review/run_data.py`, the new
`conformers/crest_sampler.py`, `pyproject.toml` (marker), `tests/conftest.py`,
`tests/e2e/acceptance_record_v0100.py`, `docs/licence-inventory.md`, and the amended pinned-literal test
`tests/unit/core/test_ts_models.py`. Nodes touched: conformers, core, review, scheduler, selectivity.
Blast radius adds: cli, energetic_span, engines, enumerator, integration, mapping, openconf_sampler,
optimize, reporting, species_runner, store, thermo, topology_audit. New planned node:
`eta_rxncat_crest_sampler` (slice 10). Slice 10 re-runs `impact --files` with the full list and records it.

### Execution checklist (one builder, one slice at a time; each separately audited)

| Slice | Name | Heavy | Depends on | TJ / lead needed |
|---|---|---|---|---|
| 01 | openconf-dependency-adapter | no | — | PM6/PM9 stop-and-report |
| 02 | minima-openconf-default | no | 01 | — |
| 03 | frozen-atoms-ts-default-caps | no | 01, 02 (extends 02's byte test and `sampler_used`) | — (Q-T2 B in hand) |
| 08 | h-relabel-identity (replan 2, TJ Q-C10 B) | no | 03 | — (its ADR is PROPOSED; the build does not wait for approval) |
| 04 | metal-species-cu-plans-tier-delta | no (PM4a, the one lead-dispatched job, has run) | 02, 03, 08 (its `ts_review` reads `identity_rule`) | — (PM4a closed by TJ Q-P4 A, T15) |
| 05 | heavy-t5-cu-reruns (lead's 05a) | **yes** | 04, 08 | step 0 offline first (R22b, replan 3); proline_N row to the lead at once |
| 09 | hc-window-cu-uma (replan 5, TJ Q-HC1 A) | **yes** (after its offline step 0 commit) | 04, 05 | step 0 offline first (R23, R23b); the operator commits the candidates; its ADR is PROPOSED (the build does not wait) |
| 06 | heavy-t1-t4-reruns-phase3 (lead's 05b) | **yes** | 05's and 09's runs done (their audits may run in parallel), 08 | writes the Phase 3 row |
| 10 | crest-provisioning-options-cache (replan 6) | no (one CPU `crest` E2E through the line) | 03, 09 audited and committed, 06 (order) | stop-and-report only if a runtime licence restricts running the binary |
| 11 | crest-wiring (replan 6) | no (the CPU `crest` E2E through the line) | 10 | — |
| 12 | heavy-crest-t5-cu (replan 6) | **yes** (after step 0's offline commit) | 11; 05's and 09's UMA records and kept stores; 06's Phase 3 row; 13's accroot (replan 7) | the lead confirms PM15's cap and timeouts; the operator commits the candidates |
| 13 | ts-topology-seed-only (replan 7, TJ Topology-R7) | no (offline re-judge; no engine) | 06 audited, with its accroot (built before 10) | the operator commits the changed Tier 3/4 sets |
| 07 | tutorial-docs-verdict (widened by replan 6) | no | 06, 12 + TJ's Phase 3 | Phase 3 |

**Replan 6 order (R6-ORDER):** 01 → 02 → 03 → 08 → 04 → 05 → 09 → 06 → **10 → 11 → 12** → TJ Phase 3
→ 07. Slice 06 needs nothing from CREST; its Phase 3 row is complete for the default path, and slice 12
appends its CREST blocks before the page goes to TJ. One builder, one slice at a time.

**Replan 7 order:** … → 09 → 06 → **13** → 10 → 11 → 12 → TJ Phase 3 → 07. Slice 13 is offline and
re-judges 06's runs, so it follows 06's audit and precedes 10. Its seed-only block joins the Phase 3 row
before the page.

**Parallel:** 03 builds while 02 is in audit (it needs 02 committed, not audited). PM4a ran after
slice 01 landed (closed, T15). Slice 05 is audited while 06 runs. 07's prose can be drafted during
05–06. Slice 08 keeps its number (ids are never renumbered) but builds fourth. Slice 09 builds
seventh, after 05 and before 06 (replan 5). **Critical path** (replan 7): 01 → 02 → 03 → 08 → 04 →
05 → 09 → 06 → 13 → 10 → 11 → 12 → TJ Phase 3 → 07.

**No descoping (TJ Q-T3 B):** v0.10.0 ships complete, even after the 12-06T02:00Z reset. The 60%
weekly usage ceiling and the host FIFO rules stand; if the meter forces a pause, the builder pauses at
a slice boundary and reports to the lead.

### Slice rules (every slice SPEC carries these)

- **SR-1 Publish.** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
  without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages carry
  no queue ids, seat addresses or home paths.
- **SR-2 Heavy runs** (slices 05–06, 09, 12, PM4a, PM15, slice 07's GFN2 tutorial E2E, the `crest` E2E
  of slices 10–11, and their audits only). **CREST (replan 6):** `ETA_RXNCAT_CREST` set in every CREST
  job, as `ETA_RXNCAT_XTB` is; runtime threads ≤ 8; CPU CREST jobs `--ram-mb 4096` inside a `MemoryMax`
  scope like the probe; a UMA job with CREST declares `--ram-mb` 6144 + PM15's cap and sets
  `ETA_RXNCAT_CREST_MEMORY_MAX_MB` (T31); the in-slot host check counts a long-lived `crest` process as
  a heavy engine, like xtb.
  Through the shared line: `hacf-host.py job run --job <name> --rig eta-rxncat-hacf --ram-mb <N> -- bash
  -c '<host check> && timeout <s> <command>'` (`<s>` from PM5, R15). `--ram-mb` is the job's own peak;
  the line admits at MemAvailable ≥ max(6144, N + 2048) MB, so UMA `--ram-mb 6144` gives the 8 GiB
  admission floor; GFN2 `--ram-mb 4096` inside `systemd-run
  --user --scope -p MemoryMax=3G -p MemorySwapMax=0`; CPU suites `--ram-mb 4096`. **No `--gpu` flag
  (M-e): UMA still runs on `device: cuda`; the in-slot host check does the GPU check.** The host check
  runs first inside the slot and blocks; a refusal is reported, not looped on. Exit 75 = busy:
  resubmit; never a verdict. `--wait-s` at most 3600. A cap kill or timeout is stop-and-report; never
  lower a floor or retry larger. `TMPDIR` on disk (never /tmp), `PYTHONFAULTHANDLER=1` for UMA,
  `ETA_RXNCAT_XTB` set (without it the xtb E2E silently skips). A background run ends by waking the lead.
  The 60% weekly usage ceiling stands (TJ Q-T3 B): a forced pause happens at a slice boundary and is
  reported. If the meter forces it inside slice 05 or 06, the running job finishes (never killed
  mid-job), no new job starts, and the builder asks the lead whether to pause there.
- **SR-3 Candidates.** Never read `spec/archive/` or `tests/candidate_outputs/`; candidates committed
  alone and checked with `git show --stat`; only TJ promotes; Phase 3 is TJ's, on a page.
- **SR-4 Determinism.** seed ≥ 1 under openconf, `num_threads=1`, the global RNG saved and restored;
  float pins checked in both uv.lock numpy forks (2.4.6 extras / 2.5.5 none). Unit-suffixed keys;
  order-free compared lists; measured tolerances; doc claims derived from records. **CREST clause
  (replan 6, M-2):** a CREST search is not reproducible at `-T 8`; a CREST ensemble is reproducible from
  the store only (ADR-0088). Tests pin mechanism, never CREST's counts; heavy results are verified by
  replaying the builder's store.
- **SR-5 Process.** In the main checkout always `uv run --no-sync`; the only sync is `uv sync --extra
  gpu --extra mlip-uma --extra opt-geometric` (after slice 01's lock change); worktree runs use
  `PYTHONPATH=<wt>/src` with the main `.venv` python, never `uv` in a worktree. Task 1
  `python3 .agents/scripts/hyper_codegraph.py index`; `hypergraph_updater.py --from-diff <start>
  --apply` once after the commit (re-index first); ruff format oracle only `uv run --no-sync ruff
  format --check . --extend-exclude spec/archive --extend-exclude spec/process`; edits via Write/Edit;
  literal `rm -f` only; stage named files; no push, tag or promote; never touch older missions or
  `PRDs/`; no new dependency beyond openconf (slice 01); CREST is an external program, not a Python
  dependency (replan 6). Commits under the machine's git identity with
  the two footer lines (`Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>`,
  `Agentic-Framework: HACF v<version> (OpenRig)`, version from `.agents/hacf-manifest.json`), no
  co-author trailer, never `--no-verify`. Ledger description cap 2000 chars.
- **SR-6 Citations.** Any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497; every
  paper relied on is in README `### References` and re-cited in E2E docs and tutorials; openconf cited
  as software (repo + version + commit); verified DOIs only; never commit PDFs;
  `tests/unit/test_references.py` green.
- **SR-7 Clean room.** Never open, clone, fetch or search Eta_Scripts or nMap; geomeTRIC stays a black
  box through eta's wrapper.

### Discrepancies (slice 01 opens `docs/prd/v0.10.0/DISCREPANCIES.md`)

| Id | Item | Resolution |
|---|---|---|
| DV-01 | No PRD zip for v0.10.0 (TJ inserted the release) | Recorded; nothing to unpack |
| DV-02 | EnumerationPlan templates have no `selectivity_atoms` field | Follow-on; parts 1+2 applied (R3) |
| DV-03 | v0.10.3 draft: GW-1 seeds-only | Changed here: `perceived_graph` searched by openconf from ≥ 1 seed (R11) |
| DV-04 | v0.7.0/v0.8.0 E2E fixtures under the larger frozen set | Not rerun (T8); listed for TJ |
| DV-05 | Pinned-bounds ETKDG (R17's old "not handled" branch; the v0.10.2 slot) | Dropped by TJ CREST Q6 A (replan 6); recorded by slice 07 (R33) |

### PROPOSED lore (registered at compile; TJ approves with `/hyper-lore-approve`)

1. **Frozen atoms** — TS active atoms plus atoms that control selectivity or product outcome; quotes
   TJ's Q-O5 text verbatim; the three parts and their reasons; never in P-RFO; `active_atom_indices`
   keeps its gate meaning; applies to minima when a step freezes one. (Amends ADR-0032's "core".)
2. **openconf-only minima default; supersedes ADR-0025's two-pass default** (kept: own proper-rotation
   dedup, mirror degeneracy, seeds never removed, two-pass as `sampler: etkdg`); filed as ADR-0079.
   Its last consequence line ("TJ's open choice (Q-T1b)") is stale: TJ chose A, recorded in item 7.
3. **openconf frozen-pose search is the default TS sampler** (amends ADR-0043): frozen atoms held;
   openconf samples only (TJ Q-T2 B); deterministic, uncached.
4. **Sampler keys omitted at default; records state the sampler** (widens ADR-0041's exception;
   `plan_sha256` does not identify the sampler across eta versions; absent `sampler_used` = legacy
   `etkdg`).
5. **openconf failure policy** (TJ Q-R2): organic minima and TS ensembles fall back to ETKDG,
   recorded; metal inputs fail clearly; ADR-0050's allow-list unchanged; CREST is a future fallback
   for all molecules in its own release.
6. **Species identity without SMILES (GW-1)** with per-ligand bond orders for openconf (C-1).
7. **Diene torsion supplement `diene_v1`** (TJ Q-T1b A): `crystalff_205` widened to {180°, ±40°}
   through openconf's public `torsion_library=`, keyed, default on, recorded by name and sha256;
   coverage limits stated; restores ADR-0025's s-cis class on the openconf default for the dienes it
   covers.

Filed at compile as ADR-0078 … ADR-0084 (items 1–7 in order).

8. **Structure identity allows H relabelling (amends ADR-0074 and the TS ensemble's identity checks;
   TJ Q-C10 B; replan 2).** Identity is the heavy-atom bond graph by index plus the H count on each heavy atom;
   hydrogens may be relabelled; a real H or proton transfer still fails; an H in a forming bond or the
   active atoms never moves; no engine input is permuted; evidence PM11. Filed by replan 2 as
   **ADR-0085**. Slice 08 builds on it as PROPOSED; TJ approves at his lore
   session.
9. **Forming H–C distance window [1.2, 1.9] Å for every forming H–C bond (amends ADR-0077; TJ Q-HC1 A;
   replan 5).** Other X–H pairs keep the global window. The evidence is PM12, and the L1_R 0.07 Å
   clearance is noted for the release that commits it. Filed by replan 5 as **ADR-0086**. Slice 09
   builds on it as PROPOSED.
10. **CREST 3.0.2 accepted as a user-downloaded subprocess TS sampler; opt-in; never a fallback (TJ
    CREST Q1 A, Q4 A, Q5 A; replan 6).** The ADR-0021 posture: LGPL parts, never vendored, linked or
    imported; file I/O in a fresh on-disk directory; version must be 3.0.2; binary sha256 recorded and
    keyed. GFN-FF default, GFN2 keyed. Every conformer is Kabsch-placed, frozen-reset and graph/clash
    checked, because v3.0.2's `$fix` is approximate (PM13). A missing binary is refused before the lock
    and propagates at run time as `EngineUnavailableError` does (ADR-0045, ADR-0050, unchanged); a
    failed search stops the node, never falls back or through. Relates to ADR-0021, ADR-0043, ADR-0050,
    ADR-0080, ADR-0082. Amends no CANON node. Filed by replan 6 as **ADR-0087**.
11. **CREST TS search is cached as a `ts_conformer_search` stage (amends PROPOSED ADR-0080 for
    `sampler: crest` only; lead CREST-Q4).** Key and payload as R26; the stage is keyed under the TS
    engine's own stage and identity with CREST's identity in `options` (the species `conformer_search`
    precedent), so `EngineTag` is unchanged (ADR-0022 holds); threads, timeout and memory cap are
    runtime and unkeyed (ADR-0016 holds); `StageKind` grows additively (ADR-0038 precedent). The raw
    block is cached; placement runs after the cache. openconf and ETKDG sampling stay uncached. A
    deleted row may change the ensemble, and the record says the samples came from a cached search. An
    audit verifies a CREST run by replaying the builder's store, never by a fresh search. If TJ changes
    ADR-0080, this node still governs `sampler: crest` alone. Filed by replan 6 as **ADR-0088**.

### Polish list (TJ's call later; not in this mission)

- Report `crystalff_205`'s single 180° angle upstream to openconf (rowansci/openconf) with PM10's
  numbers. TJ decides whether and when (Q-T1b A: "not now").
- Report CREST v3.0.2's single-range `atoms:` parser crash and its approximate `$fix` upstream to
  crest-lab/crest with PM13's numbers. TJ decides whether and when (replan 6).

### Conflicts with other plans (updates `CONFLICTS_rev1`)

- **Pinned-bounds:** dropped (TJ CREST Q6 A, replan 6); the v0.10.2 slot is empty. The v0.10.2
  precompile drafts that hold a pinned-bounds slot need the lead's edit, outside this mission.
- **CREST:** opt-in TS sampler here (slices 10–12, replan 6); CREST as the general fallback for all
  molecules (TJ Q-R2) stays a later release. v0.11.0 (option C) is unchanged.
- **v0.10.3:** GW-1 and both carries move here; v0.10.3 keeps its Ru case. Its 4atrans uses
  `perceived_graph` from v0.10.0, seeds-only for the literature comparison.
- **v0.10.1 rebase (after this verdict):** its CPA case is seeds-only, so no sampler runs. It can still
  move through (1) a TS pre-relax or graft step under the larger frozen set; (2) its two fixtures that
  dump `TSEnsembleOptions` (`tests/fixtures/v0.10.1/cpa-aza-cope-falcone2021.{gfn2,uma}/scheduler_run.json`,
  M-7), which the byte test must cover after the rebase; (3) unit tests on default species paths, which
  are now openconf-only and can lose classes, not just members (L-b). The rebase reruns its gates and
  diffs its records; every change is a Phase 3 delta. uv.lock is re-locked, never text-merged.

### Dependencies

Runtime: numpy, scipy, pydantic, pyyaml, rdkit, pyscf core **+ openconf 0.0.21** (MIT; closure numpy,
rdkit, Pillow, all already present). Engines unchanged: `xtb_subprocess` GFN2 (ADR-0021),
`uma_direct` (ADR-0020). Python ≥ 3.12, < 3.14. External programs: xtb 6.8.0 (ADR-0021) and, opt-in,
**CREST 3.0.2** (LGPL-3.0, user-provisioned; asset sha256
`8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d`; replan 6).

## 6. Negative Constraints

- openconf's FF energies select its output; eta never reports, windows, weights or thermo-uses them
  (M-2).
- DO NOT import openconf private modules. DO NOT run it multithreaded, with seed < 1, or without
  restoring the global RNG (H-3).
- DO NOT widen `active_atom_indices`, freeze atoms in P-RFO, change a TS gate threshold or tune a Tier
  window to absorb a change. The one exception is TJ's own H–C forming window (R23, Q-HC1 A), which
  was checked against TJ's 83 good TSs before pinning (PM12).
- DO NOT fall back to ETKDG silently, for a metal-containing input, or on a code outside T7's list.
- DO NOT change `perceive_bonds` or bond perception (GW-2 belongs to v0.10.4). The only change to
  identity comparisons is slice 08's H-relabel rule (R22, T20, TJ Q-C10 B). DO NOT bind charged
  species.
- DO NOT invent `selectivity_atoms`, forming bonds or reaction metadata for a structure without a
  source; the Cu TS forming bonds are exactly TJ's named pairs (T15, Q-P4 A), with no others added.
- DO NOT key `sampler` in stage options; DO NOT change ETKDG-path stage options.
- DO NOT touch v0.10.1–v0.10.5 case data. DO NOT read `spec/archive/` or `tests/candidate_outputs/`
  (v0.9.0's promoted fixtures are readable). No PDFs. Never open Eta_Scripts/nMap. `PRDs/` read-only.
- No heavy work outside SR-2. No `--gpu` flag. No syncing `uv run`. No `uv` in a worktree.
- **CREST (replan 6):** DO NOT make CREST the TS default, add it to T7's fallback chain, or widen the
  minima `Sampler`. DO NOT fall back from a failed CREST run, or add a CREST code to ADR-0050's
  allow-list. DO NOT skip placement, reset or the post-reset check for any CREST conformer, even at 0
  drift, or run a CREST start into pre-relaxation without the check. DO NOT write a `--cinp` `atoms:` line
  with one item. DO NOT report, window, weight or thermo-use CREST energies. DO NOT key threads, timeout
  or the memory cap, or add a CREST `EngineTag`. DO NOT change slice 03's frozen-atom definition, any
  `constrained_core` or TS gate. DO NOT run GFN2 CREST heavy jobs or Tier 1–4 CREST reruns. DO NOT
  vendor, link, import or redistribute CREST, or track its `latest` build. DO NOT let a CREST E2E pass
  with `ETA_RXNCAT_CREST` unset. DO NOT cache a failed CREST run. DO NOT put CREST's scratch on tmpfs.
  DO NOT edit committed plan files (new `*.crest.*.plan.yaml` only). DO NOT build pinned-bounds ETKDG.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Every result changes; TJ's review load grows | One delta table per tier × engine; the page leads with rows whose outcome changed |
| A Tier pass flips to fail | Reported as a finding, never tuned; TJ decides per row |
| Tier 1 s-cis lost under openconf | TJ Q-T1b A: `diene_v1` restores it (PM10: 8/10 vs 0/2); Tier 1's full gate kept; uncovered rotors stated as a Known issue |
| TS ensembles shrink to 1–5 | TJ Q-T2 B: every selectivity change on the page |
| openconf adds members, walls grow | PM5 budgets and timeouts, `openconf_max_out` only where PM5 needs it, R15 order; no descoping (Q-T3 B), pause at a slice boundary |
| proline_N "not handled" | Reported; pinned-bounds returns; TJ asked where; CREST release informed |
| Cu TS does not re-locate / downhill relax lands elsewhere | PM4b and R14b stop-and-report (PM4a closed, T15) |
| Automorphism caps at ~100 atoms | Slice 03 owns them; tests at ~100 atoms |
| openconf v0.0.x churn | Exact pin, guard, keyed version, public API only, vendoring fallback |
| GW-1 size | Its own part of slice 04 |
| A future openconf changes or drops `crystalff_205` | `openconf_torsion_supplement_mismatch` guard; exact pin; upgrade is its own slice |
| CREST adds no distinct UMA member on the organic TSs (PM13 predicts 0) | Reported, never gated; shown beside openconf (US-11) |
| A CREST job overruns 3960 s | PM15 measures first; `max_research` or per-template split; else stop-and-report (R6-M5) |
| CREST's memory is under-declared inside the UMA job | Own capped scope; `--ram-mb` = 6144 + PM15's cap; on-disk scratch (T31) |
| Broken CREST starts spend the budget (seed checks are off on the plan path) | The unconditional post-reset check (T32) |
| The audit cannot re-derive a stochastic search | Replay from the builder's store (M-9, ADR-0088) |
| The runtime licences restrict use | Read in slice 10; stop-and-report only if running is restricted |
| The loose start does not reproduce | Reported "not reproduced"; the fixture still tests the selection |

## 8. Success Metrics

| Goal | Done when |
|---|---|
| G1 | Licence gate exit 0 listing openconf 0.0.21 MIT; adapter tests green in both numpy forks (determinism, RNG restored, seed 0 refused, NoImplicit, pool_max, C-1 planarity) |
| G2 | Frozen-atom tests cover each reason and code; FrozenAtoms recorded in RunData; lore filed |
| G3 | Byte-equality test green over every committed plan and fixture; ETKDG stage options = v0.9.0's; `diene_v1` s-cis recovery test green (≥ 1 with, 0 without); `sampler_used` in records, RunData, bundle and summary; fallback tests green; proline_N offline test ≥ 1 distinct `openconf:` sample; CPU suite green with PM7's re-pins |
| G4 | GW-1 fake-engine tests pass; caps recorded, never crash, at ~100 atoms; Cu plans bind with T15's named pairs; R14b offline test green; delta step emits `tier_delta.json`; the R13b `ts_review` step's offline test green; R10c's donor-bond tests green (slice 03); slice 08's PM11 fixture tests green (11/11, s2/s10 merge onto s7) and every committed dump byte-equal |
| G5 | `ACCEPTANCE_RESULT.json` has `tier_delta` for 5 tiers × 2 engines, `proline_n_openconf`, the Cu TS and Cu minimum rows, `t1_scis_supplement` (reported); the Phase 3 row carries the TS confirm/reject table (T16); TJ's Phase 3 answer |
| G6 | Tutorial E2E green; scrub exit 0; verdict files and design export exist |
| G7 | Byte-equality test green with `crest_method`; validation codes tested per sampler; writer test (≥ 2 items) green; fake-binary cache tests green (miss, hit, key changes, runtime knobs hit, no failure row, process-group kill); licence row with both runtime licences read; the real-binary `crest` E2E green, and `ETA_RXNCAT_ACCEPTANCE=1 uv run --no-sync pytest -m crest <the E2E>` with `ETA_RXNCAT_CREST` unset exits ≠ 0 and ≠ 5 |
| G8 | Placement/reset mechanism tests and pins P1–P3, X1 caught; the ETKDG-trap test green; no non-CREST source under `crest`; outcome codes tested and off the allow-list; the pre-lock refusal tested (no record, no lock); `crest_vs_openconf` offline test green |
| G9 | PM15 recorded (walls, peak RSS, cap, `max_research`, timeouts) and confirmed by the lead; Tier 5 and Cu CREST UMA runs exit 0 with the gates as R30; R31 reported; `ACCEPTANCE_RESULT.json` rows `crest_t5_uma`, `crest_cu_ts_uma`, `crest_loose_pucker_diagnostic`; the operator's commit verified by sha256; the Phase 3 CREST blocks appended to slice 06's row |
| G10 | README References carry both Pracht DOIs (Crossref re-verified); tutorial CREST section; CHANGELOG Added; roadmap line rewritten; DV-05 recorded; `tests/unit/test_references.py` green |
| G11 | Tests (a)–(f) green and pins M1–M4 caught; ten runs re-judged offline (t1/t2/t5 byte-equal; t3.gfn2 and t4.gfn2 topology row pass; other t3/t4 statuses unchanged); `ACCEPTANCE_RESULT.json` regenerated; the operator's commit of the Tier 3/4 sets verified by sha256; the seed-only block on the Phase 3 row |

## Slices

<!-- BEGIN HACF GENERATED: slices -->
| id | slice | intent |
|---|---|---|
| OPR.0.10.0.1 | slices/01-openconf-dependency-adapter | Add openconf 0.0.21 as a core dependency on Python 3.12+ behind a deterministic, RNG-isolated, version-guarded adapter with a per-ligand metal-molecule builder, and commit openconf's Cu TS with its provenance and model terms. |
| OPR.0.10.0.2 | slices/02-minima-openconf-default | Make openconf the dump-stable minima default with ETKDG as a keyed option whose stage options stay v0.9.0's, a recorded automatic ETKDG fallback for organic species, and sampler_used in every record, the bundle and the summary. |
| OPR.0.10.0.3 | slices/03-frozen-atoms-ts-default-caps | Make frozen atoms (active, face closure, selectivity_atoms) a computed, recorded set used by the TS sampler and pre- and graft relaxation, make openconf frozen-pose samples the TS default with a recorded organic fallback and clear metal failure, and record automorphism caps with metal-safe dedup. |
| OPR.0.10.0.4 | slices/04-metal-species-cu-plans-tier-delta | Make metal minima plannable as perceived_graph species searched by openconf, record capped sigma as provisional, write the Cu TS plans from PM4a's forming bonds and the offline-tested Cu minimum recipe, apply TJ's Tier 1 change and add the tier delta step and reported s-cis row. |
| OPR.0.10.0.5 | slices/05-heavy-t5-cu-reruns | First, offline, extend the H-relabel identity rule to the template-fallback pre-relax check and test the refined-face relabel (replan 3); then run Tier 5 on GFN2 then UMA with the proline_N row sent to the lead at once, then re-locate the Cu TS on GFN2 and UMA and compute the Cu minimum on UMA, committing each candidate set alone with its tier delta, walls and acceptance rows. |
| OPR.0.10.0.6 | slices/06-heavy-t1-t4-reruns-phase3 | Rerun Tiers 1-4 on GFN2 then UMA on the openconf default, record the reported Tier 1 s-cis supplement row, commit candidates alone with tier deltas, extend the acceptance record and write TJ's one Phase 3 row body. |
| OPR.0.10.0.7 | slices/07-tutorial-docs-verdict | After TJ's Phase 3 answer, write the openconf tutorial and its GFN2 E2E, the citations, version 0.10.0, CHANGELOG Breaking, README Known issues and the CREST roadmap line, the DISCREPANCIES and the scrubbed design export, and close on a verdict. |
| OPR.0.10.0.8 | slices/08-h-relabel-identity | Accept TS samples and topology-audit structures whose only difference from the reference is relabelled hydrogens (same heavy-atom bonds, same H count per heavy atom), relabel their coordinates before face, orientation and dedup, and record the identity rule that accepted each one. |
| OPR.0.10.0.9 | slices/09-hc-window-cu-uma | Add TJ's forming H-C distance window of 1.2-1.9 Angstrom for every forming H-C bond with its tests, mutation pins and the gate-diagnosis step in the repository, then re-locate the Cu TS on UMA with its committed plan and compute the Cu minimum by R14b, handing the candidate sets to the operator with a sha256 manifest. |
| OPR.0.10.0.10 | slices/10-crest-provisioning-options-cache | Add sampler: crest with its one key crest_method, dump-stable and validated per sampler; a user-provisioned, version-checked, licence-read CREST 3.0.2 runner with a two-item atoms writer, process-group timeout, memory cap and on-disk scratch; and the raw ts_conformer_search cache keyed under the TS engine's own stage, with fixtures as mechanism inputs and a CPU crest E2E. |
| OPR.0.10.0.11 | slices/11-crest-wiring | Wire sampler: crest into the TS ensemble so CREST samples are Kabsch-placed, frozen-reset and graph/clash-checked through one call site before the unchanged tail, refuse a CREST plan without a usable binary before the lock, stop a failed search with no fallback, record what ran, and add the offline crest_vs_openconf step. |
| OPR.0.10.0.12 | slices/12-heavy-crest-t5-cu | Size every CREST heavy job by a CPU measurement of CREST's wall and memory within the 3960 s ceiling, then run Tier 5 and the located Cu TS on UMA with sampler: crest beside the openconf results plus one reported loose-pucker search on proline_N, append one CREST block per TS template to the Phase 3 row, and hand the candidates to the operator with a sha256 manifest. |
| OPR.0.10.0.13 | slices/13-ts-topology-seed-only | Apply TJ's replan 7 rule to the Tier 3/4 TS topology row (every existing ts_sample audit allows exactly the forming bonds and at least one exists; a seed-only TS node is reported by name, not failed) with a reported seed_only_nodes companion, tests and mutation pins, then re-judge all ten tier x engine runs offline, regenerate the acceptance record and hand the changed candidate files to the operator. |
<!-- END HACF GENERATED: slices -->

## Status

- compiled
