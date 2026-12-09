# Phase 3 body, v0.10.4 (slice 06): TJ's review batch

Nothing here is promoted. A seat wrote this from measured scratch files; every table cell is a number from a file named in `missions/release-0.10.4/slices/06-ensemble-e2e-phase3/proof/`. The page for TJ is built from this body by the advisor; NHC structures appear only on TJ's private page, from the local NHC bundle (TJ (i), ADR-0099). This body holds no NHC coordinates.

Every ΔG on this page is a Gibbs free energy of the quasi-RRHO scheme of Grimme, S. *Chem. Eur. J.* **2012**, 18, 9955–9964, doi:10.1002/chem.201200497 (mission SR-6). CREST and openconf energies are sampling-level provenance, never chemistry results.

## 0. What TJ decides

1. **CPA's ensemble ee** (section 2): 28.5 % favouring major, against 94.2 % seeds-only and the withdrawn 33.7 % favouring minor. Confirm or reject each CPA member (section 3), including the four members slice 15 recovered on major.
2. **Q-RT3, the four `in_gap` sampler merges** (section 6.3): confirm that a merge between 0.507 Å and D = 0.781 Å at the CREST pre-dedup is acceptable when the merged start would not have been searched.
3. **Scrambling review** (F8, section 5): the structures and their faces, from the advisor's page.
4. **Open items** (section 7): RT-10 for NHC, the search-cap coverage, proline_N, the dedup share of wall time.
5. Promotion A, B or C (section 8).

## 1. Slice 03's identity panel

Source: `missions/release-0.10.4/slices/03-identity-e2e/proof/01-execute.md`, "Expected vs observed, per node" and "Ru GFN2 last_frame_identity". The slice 03 page predates the export fix (slice 12), so its bundle lacks the GFN2 last frames; they are quoted from slice 03's run record.

| Plan | Observed |
|---|---|
| CPA UMA | A-1, B-1 kept; TS-1-major and TS-1-minor members, ν −229.1 and −226.7 cm⁻¹; no chemistry reason; K1, K2 pass |
| Ru UMA | int4atrans kept; TS_cis member with metal contacts formed Ru0–N25 2.607, Ru0–C33 2.177, Ru0–C40 2.346 Å (reference 2.821, 2.912, 3.448); TS_trans member; K1, K2, K5 pass |
| NHC gate UMA | M4, R2 kept; TS5RR member with `h_move` [H86, O69, N85], ν −484.7; TS5SS member, ν −445.9; K1 pass (3.554 against shipped 3.476) |
| Ru GFN2 | int4atrans excluded `identity_changed:h_count_differs` (H79 moved N75 → Ru0) |

**Ru GFN2 last frames** (slice 03's run record, `ts_units[*].ensemble.last_frame_identity`):

| TS | search outcome | last frame |
|---|---|---|
| TS_cis | `seed:ts_search_failed:mode_lost` | `h_count_differs`: H79 moved N75 → Ru0 |
| TS_trans | `seed:ts_search_failed:max_steps` | `h_count_differs`: H79 moved N75 → Ru0 |

The identity records of all three cases exist under `docs/prd/v0.10.4/identity/` (Ru as slice 03 wrote it; CPA and NHC re-derived against the current `case.yaml`, judged rows identical, `comparison_rederived` in each).

## 2. Gated rows: shipped, v0.10.4 re-run, ensemble

The ensemble column is this slice's value. The re-run column is slice 03's seeds-only run at v0.10.4 (identity record: judged rows identical). `K1`, `K2` and `K5` of the seeds-only plan read `plan_run_missing` in the ensemble runs because the seeds-only plan is not in those runs; the ensemble rows `K1e`, `K2e`, `K5e` carry the values.

| Row | quantity | shipped | v0.10.4 re-run | ensemble | window / gate | verdict (ensemble row) | members behind the ensemble value | `lowest_is_seed` |
|---|---|---|---|---|---|---|---|---|
| Ru K1 | ΔΔG‡ TS_trans − TS_cis, kcal/mol | 5.3468 | 5.3829 | 5.6333 | sign | pass | TS_cis 2, TS_trans 3 | true, true |
| Ru K2 | ΔG‡ int4atrans → TS_trans, kcal/mol | 15.9168 | 15.8800 | 15.5741 | [14.4, 20.0] | pass | TS_trans 3 | true |
| Ru K5 | ΔΔE‡ TS_trans − TS_cis (electronic), kcal/mol | 2.4242 | 2.4243 | 2.4244 | sign | pass | TS_cis 2, TS_trans 3 | true, true |
| CPA K1 | ΔG‡ A-1 → TS-1-major, kcal/mol | 27.2681 | 27.2713 | 26.5106 | [21.9, 28.4] | pass | major 4 | false |
| CPA K2 | ΔG_r B-1 − A-1, kcal/mol | −6.3846 | −6.3844 | −6.3861 | [−10.7, −5.2] | pass | none (minima only: A-1 1, B-1 1) | n/a |
| NHC K1 | ΔΔG‡ SS−RR, kcal/mol | 3.4759 | 3.5538 | 3.5865 | sign | pass | TS5RR 1, TS5SS 1 | false, false |

Ru: a ruled break of the old Q-I3 rule is carried with the Ru rows (TJ Q-I3-R, 12-08 15:06Z, "B: report with a note"). The old rule's positive-mode margin flagged 6 excluded TS_cis members on one wrong-face saddle at ν ≈ −495 cm⁻¹, which the face check had already excluded; TJ replaces the rule in v0.11.0. The 6 rows are in section 3 under Ru TS_cis. Every other searched member (21 of 27) passes 0.40 / 0.32.

NHC: both pathways kept ONE member at the gate level (RT-10, section 7), so the NHC ensemble value is the seed's own; it carries no ensemble benefit.

### 2.1 CPA's ensemble ee (ungated; TJ's route (b), the absolute orientation check under F8 route A)

CPA's ee has no `K3e` row; it is reported in the summary and here, and gated nowhere.

| value | ΔΔG‡ (kcal/mol) | ee | favours | status |
|---|---|---|---|---|
| **ensemble, slice 15 fix (this run)** | +0.347 | **28.48 %** | **major** | released for TJ's review, interim until v0.11.0 (ADR-0101) |
| seeds-only (v0.10.1 fixture) | +2.082 | 94.22 % | major | shipped |
| ensemble before the fix (slice 14 rerun) | −0.416 | 33.71 % | minor | **withdrawn** (major had one member; its 10 re-searches all failed `no_reaction_mode`) |

**Why the ensemble value is far below the seeds-only value.** Major now has four near-degenerate kept members (G within 0.36 kcal/mol of one another, weights 0.268, 0.279, 0.294, 0.160). That is worth about RT ln 4 in the pathway's Boltzmann free energy. Minor is dominated by one member, crest:7, at weight 0.857, which lies 2.40 kcal/mol below minor's seed. Together these move the pathway difference from 2.08 kcal/mol (seeds) to 0.35 kcal/mol (ensemble), and the earlier 0.42 favouring minor was an artefact of major having only its seed.

**TJ's C, the fix (interim until v0.11.0).** Slice 15 (ADR-0101, PROPOSED until TJ approves it): in an ensemble re-search on CPA, P-RFO's first step follows the start's single negative Hessian mode when exactly one eigenvalue lies below −1.0×10⁻³ Eh/Bohr²; otherwise it keeps the old forming-stretch pick. The old pick scored CPA major's near-synchronous TS at 0.568 against a 0.60 floor, so all 10 major re-searches failed before step 0. The bar is never tuned, and only CPA's plan declares it (`research_initial_mode: single_negative`); NHC and Ru are unchanged. In this run **all 20 re-searches had K = 1, followed the single negative mode, and converged** (major forming overlap 0.566–0.569; minor 0.742–0.747, where the old pick chose the same mode).

## 3. Every gated TS's members: confirm or reject (Q-C8)

Per member: ν, the forming-stretch overlap against the per-TS threshold (Ru only; CPA and NHC use the global 0.50 and set none), the highest non-reaction overlap, the end distances of the pairs, the GFN-FF→UMA re-ranking, G relative to the pathway's lowest kept member, weight, face, whether it is in the 8.7 kcal/mol window, and for CPA the centre |V| with the absolute signs. TJ confirms or rejects each row on the advisor's page.

### Ru metathesis (Martinez 2022)

**TS_cis** (gate level uma): 2 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | seed | -346.5 | 0.519 (0.35) | 0.206 | C1-C95 2.063 | - | 0.00 | 0.8592 | [1] | True |
| 7 | crest:95 | -360.3 | 0.474 (0.35) | 0.138 | C1-C95 2.018 | 2.99 | 1.07 | 0.1408 | [1] | True |

Excluded at TS_cis: start 1 (crest:0) face_mismatch; start 2 (crest:5) ts_validation_failed; start 3 (crest:15) outside_window; start 4 (crest:28) face_mismatch; start 6 (crest:35) face_mismatch; start 8 (crest:96) outside_window; start 9 (crest:99) face_mismatch; start 10 (crest:139) face_mismatch

**TS_trans** (gate level uma): 3 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | seed | -347.3 | 0.420 (0.35) | 0.283 | C1-C94 2.084 | - | 0.00 | 0.5242 | [1] | True |
| 5 | crest:16 | -388.7 | 0.432 (0.35) | 0.197 | C1-C94 2.016 | 1.75 | 1.74 | 0.0277 | [1] | True |
| 6 | crest:35 | -362.4 | 0.440 (0.35) | 0.152 | C1-C94 2.120 | 0.11 | 0.09 | 0.4481 | [1] | True |

Excluded at TS_trans: start 2 (crest:4) outside_window; start 10 (crest:145) outside_window

### CPA aza-Cope (Falcone 2021)

**TS-1-major** (gate level uma): 4 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window | |V| at centres 5,10 (A^3), signs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | crest:10 | -229.3 | - (-) | - | C0-C1 1.728, C5-C10 1.726, N7-H13 1.038, O31-H13 1.726 | -0.11 | 0.06 | 0.2676 | [-1] | True | 2.214, 2.678; [-1, -1] |
| 3 | crest:11 | -229.1 | - (-) | - | C0-C1 1.728, C5-C10 1.725, N7-H13 1.038, O31-H13 1.720 | 0.05 | 0.03 | 0.2789 | [-1] | True | 2.215, 2.678; [-1, -1] |
| 8 | crest:34 | -212.3 | - (-) | - | C0-C1 1.706, C5-C10 1.739, N7-H13 1.033, O31-H13 1.778 | -0.23 | 0.00 | 0.2937 | [-1] | True | 2.230, 2.684; [-1, -1] |
| 10 | crest:47 | -209.9 | - (-) | - | C0-C1 1.703, C5-C10 1.742, N7-H13 1.032, O31-H13 1.790 | -0.19 | 0.36 | 0.1598 | [-1] | True | 2.231, 2.683; [-1, -1] |

**TS-1-minor** (gate level uma): 5 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window | |V| at centres 5,10 (A^3), signs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | crest:0 | -223.0 | - (-) | - | C0-C1 1.673, C5-C10 1.781, N7-H13 1.029, O31-H13 1.875 | 2.66 | 1.55 | 0.0625 | [-1] | True | 2.293, 2.749; [1, 1] |
| 2 | crest:1 | -226.8 | - (-) | - | C0-C1 1.673, C5-C10 1.784, N7-H13 1.028, O31-H13 1.876 | 2.06 | 2.40 | 0.0148 | [-1] | True | 2.295, 2.763; [1, 1] |
| 3 | crest:3 | -222.7 | - (-) | - | C0-C1 1.674, C5-C10 1.780, N7-H13 1.028, O31-H13 1.877 | 2.13 | 2.51 | 0.0123 | [-1] | True | 2.292, 2.757; [1, 1] |
| 7 | crest:7 | -216.8 | - (-) | - | C0-C1 1.717, C5-C10 1.732, N7-H13 1.038, O31-H13 1.721 | 0.42 | 0.00 | 0.8572 | [-1] | True | 2.227, 2.732; [1, 1] |
| 8 | crest:9 | -219.0 | - (-) | - | C0-C1 1.674, C5-C10 1.778, N7-H13 1.029, O31-H13 1.876 | 3.34 | 1.65 | 0.0531 | [-1] | True | 2.289, 2.745; [1, 1] |

### NHC (Wang 2020), numbers only

**TS5RR** (gate level uma): 1 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 | crest:10 | -484.7 | - (-) | - | C3-C71 2.182, N85-H86 1.039, O69-H86 1.693 | 4.77 | 0.00 | 1.0000 | [1] | True |

**TS5SS** (gate level uma): 1 kept member(s), window 8.7 kcal/mol, G relative to the lowest kept member.

| member | source | nu (cm-1) | forming-stretch overlap (threshold) | max non-reaction overlap | end distances (A) | GFN-FF re-ranking (kcal/mol) | dG (kcal/mol) | weight | face | in window |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | crest:40 | -445.9 | - (-) | - | C3-C71 2.182, N85-H86 1.035, O69-H86 1.733 | 4.62 | 0.00 | 1.0000 | [1] | True |


### 3.1 The old Q-I3 rule on Ru: the 6 rows (ruled, report with a note)

| TS_cis start | source | excluded reason | ν (cm⁻¹) | reaction overlap | highest non-reaction overlap (limit 0.32) |
|---|---|---|---|---|---|
| 1 | crest:0 | face_mismatch | -495.4 | 0.511 | 0.338 |
| 2 | crest:5 | ts_validation_failed | -495.7 | 0.511 | 0.335 |
| 4 | crest:28 | face_mismatch | -495.4 | 0.511 | 0.338 |
| 6 | crest:35 | face_mismatch | -495.5 | 0.511 | 0.334 |
| 9 | crest:99 | face_mismatch | -495.4 | 0.511 | 0.338 |
| 10 | crest:139 | face_mismatch | -495.4 | 0.511 | 0.338 |

### 3.2 CPA: major's recovered members against minor's crest:7

The forming pair is C5–C10 and the breaking pair C0–C1. The mode components are the unit-norm imaginary mode's displacement along each bond axis.

| member | C5–C10 / C0–C1 (Å) | ν (cm⁻¹) | mode component C5–C10 / C0–C1 | G relative to its pathway's seed (kcal/mol) |
|---|---|---|---|---|
| major crest:10 (start 2) | 1.726 / 1.727 | −229.3 | −0.725 / +0.705 | +0.02 |
| major crest:11 (start 3; the seed's own core) | 1.725 / 1.728 | −229.1 | −0.722 / +0.708 | 0.00 |
| major crest:34 (start 8) | 1.739 / 1.706 | −212.3 | −0.774 / +0.587 | −0.03 |
| major crest:47 (start 10) | 1.741 / 1.703 | −209.9 | −0.780 / +0.570 | +0.33 |
| minor crest:7 (start 7) | 1.732 / 1.717 | −216.8 | −0.756 / +0.625 | −2.40 |
| minor seed | 1.784 / 1.672 | −226.7 | −0.925 / +0.389 | 0 |

Major starts 8 and 10 are crest:7's analogues (a shorter C5–C10, C0–C1 near 1.70–1.72 Å, the mode shared between the two bonds), but they lie within 0.03 and 0.33 kcal/mol of major's seed core, while crest:7 lies 2.40 kcal/mol below minor's seed.

### 3.3 Minor's kept-set change (a tie, same structures)

The ten minor re-searches reproduce the slice 14 run: final geometries within 1×10⁻⁴ Å (largest displacement 0.0000–0.0001 Å), ΔE 0.000 kcal/mol, equal step counts except start 2 (4 → 3 steps). crest:7's weight moved 0.8579 → 0.8572 and minor's pathway G by +0.003 kcal/mol. The kept-index set changed from {1, 3, 7, 8, 9} to {1, 2, 3, 7, 8} only because starts 2 (crest:1) and 9 (crest:10) are the same structure (ΔG about 0.002 kcal/mol, displacement about 0 Å): the dedup keeps a different representative of that tie. The five structures are the same.

## 4. Window records and coverage

The pre-optimisation window is 8.7 kcal/mol = 6.72 (the measured GFN-FF→UMA basis, TJ Q-I8) + 2.0 margin; the drift ceiling is 0.50 Å. The measured re-ranking gap per case (offline check 3; xtb 6.8.0 GFN-FF with `$fix`; scripts in the proof):

| case | largest |re-ranking| over kept members (kcal/mol) | per TS | limit |
|---|---|---|---|
| Ru | 2.99 | TS_cis 2.99 (1 kept compared); TS_trans 1.75 (2 kept compared) | 6.72 |
| CPA | 3.34 | TS-1-major 0.23 (4 kept compared); TS-1-minor 3.34 (5 kept compared) | 6.72 |
| NHC | 4.77 | TS5RR 4.77 (1 kept compared); TS5SS 4.62 (1 kept compared) | 6.72 |

Coverage per TS node at the gate level (sampler CREST, then ensemble):

| run | TS | CREST conformers | distinct starts | searched | `max_research` reached | refused starts | members kept |
|---|---|---|---|---|---|---|---|
| ru-after | TS_cis | 579 | 65 | 10 | True | - | 2 |
| ru-after | TS_trans | 758 | 59 | 10 | True | {'identity_changed': 37} | 3 |
| cpa-after | TS-1-major | 68 | 16 | 10 | True | - | 4 |
| cpa-after | TS-1-minor | 414 | 119 | 10 | True | - | 5 |
| nhc-after | TS5RR | 524 | 136 | 10 | True | {'frozen_drift': 45} | 1 |
| nhc-after | TS5SS | 361 | 56 | 10 | True | {'frozen_drift': 130} | 1 |

Every ensemble reached `max_research` (10 searched starts): the searched set is the first ten distinct starts in CREST's order, so the later starts (up to 135 of 136 for NHC TS5RR, 109 of 119 for CPA minor) were not searched (section 7).

Minima (pool, survivors, members; dedup merges, none in gap): Ru int4atrans pool 9 → 1 member; NHC M4 pool 25 → 5 members, R2 pool 13 → 3 members (1 dropped); CPA A-1 and B-1 one member each.

## 5. The F8 cover, in plain words (ADR-0100, PROPOSED until TJ approves it)

The face check compares the sign product of two forming-bond volumes, which a mirror image does not change; CPA's two SI seeds, one per enantiomeric pathway, share the face `(−1,)`. Slice 14 turns on an absolute check at declared centres (CPA atoms 5 and 10; NHC atoms 3 and 71): each member's signed volume (Å³) at each centre must have the seed's sign, and a volume with |V| < 0.5 Å³ at any centre is `orientation_ambiguous`. It runs on every member of these plans, kept or excluded.

| case / pathway | starts searched (incl. seed) | `orientation_mismatch` | `orientation_ambiguous` | smallest |V| (Å³) | starts with the seed's absolute signs |
|---|---|---|---|---|---|
| CPA major | 11 | 0 | 0 | 2.214 | 11 of 11 |
| CPA minor | 11 | 0 | 0 | 2.227 | 11 of 11 |
| NHC TS5RR | 11 | 0 | 0 | 0.914 | 11 of 11 |
| NHC TS5SS | 11 | 0 | 0 | 0.856 | 11 of 11 |

No member sits inside ε = 0.5 Å³ (ε changes only on TJ's word). The full |V| tables are scratch files named in the proof (CPA: committed numbers in the acceptance record's inputs; NHC: local numbers only).

## 6. Dedup before / after (ADR-0098; slices 08–11)

**D = 0.781 Å** (TJ Q-D6 A, kept by b′) with the two ends under the rotor rule: 0.507 Å (CPA TS-1-major's, the `in_gap` threshold) and 1.026 Å; the frame is the construction of slices 10 and 11. The rotor rule, in one sentence: hydrogens on a free rotor are left out of the pair comparison, and every refusal is recorded. Slice 08's B = 0.3063 Å and B_H = 0.2487 Å and slice 09's regression inventory are in `docs/prd/v0.10.4/DEDUP_BODY_08.md` and `dedup_regression.md`. **Released numbers do not move:** the released Ru TS_cis (v0.10.3), CPA (v0.10.1) and NHC (v0.10.2) values are seeds-only; the ensemble values above are new numbers, not a change to a released one.

### 6.1 The per-TS table (real runs)

Before = the code at slice 09's Start (a8513add, ADR-0096/ADR-0083 heavy-only dedup), with slice 13's memory patch, in a throwaway worktree, a fresh store, the same plan; after = this slice's runs. CREST is not deterministic between runs, so the two runs' pools differ; the same-pool rows below isolate the dedup. CPA has no before job (the all-H automorphism dedup is under the cap); its replay is in 6.2.

| run | TS | CREST conformers | distinct starts | searched | members kept | D (Å) | free-rotor H | sampler merges / in_gap | largest sampler displacement (Å) | ensemble merges / in_gap | largest ensemble displacement (Å) | largest merged group n (RT ln n, kcal/mol) | ensemble merges with |ΔG| > 0.05 (ADR-0044) | largest |ΔG| (kcal/mol) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ru-before | TS_cis | 481 | 48 | 10 | 1 | heavy-only (old code) | n/r | not recorded | not recorded | 6 / 0 | - | 4 (0.82) | 1 | 0.137 |
| ru-before | TS_trans | 584 | 31 | 10 | 2 | heavy-only (old code) | n/r | not recorded | not recorded | 7 / 0 | - | 6 (1.06) | 1 | 0.053 |
| ru-after | TS_cis | 579 | 65 | 10 | 2 | 0.781 | 21 | 514 / 0 | 0.489 | 1 / 0 | 0.000 | 2 (0.41) | 0 | 0.000 |
| ru-after | TS_trans | 758 | 59 | 10 | 3 | 0.781 | 24 | 662 / 1 | 0.517 | 6 / 0 | 0.032 | 5 (0.95) | 1 | 0.088 |
| nhc-before | TS5RR | 429 | 101 | 10 | 1 | heavy-only (old code) | n/r | not recorded | not recorded | 10 / 0 | - | 11 (1.42) | 3 | 0.134 |
| nhc-before | TS5SS | 368 | 78 | 10 | 1 | heavy-only (old code) | n/r | not recorded | not recorded | 10 / 0 | - | 11 (1.42) | 1 | 0.104 |
| nhc-after | TS5RR | 524 | 136 | 10 | 1 | 0.781 | 12 | 343 / 0 | 0.452 | 10 / 0 | 0.013 | 11 (1.42) | 2 | 0.219 |
| nhc-after | TS5SS | 361 | 56 | 10 | 1 | 0.781 | 12 | 175 / 0 | 0.493 | 10 / 0 | 0.000 | 11 (1.42) | 0 | 0.003 |
| cpa-after | TS-1-major | 68 | 16 | 10 | 4 | 0.781 | 0 | 52 / 0 | 0.393 | 7 / 0 | 0.007 | 6 (1.06) | 0 | 0.010 |
| cpa-after | TS-1-minor | 414 | 119 | 10 | 5 | 0.781 | 0 | 295 / 3 | 0.549 | 6 / 0 | 0.001 | 5 (0.95) | 0 | 0.003 |

The before runs' code records no pairing, displacement or margin; their sampler merges are not counted per pair (distinct starts only).

**NHC TS5RR: the same-pool replay keeps 136 distinct starts today against 113 under the heavy-only dedup; TS5SS 56 against 50.** (Slice 11's stored-block figure for TS5RR, 51 against 45, is on its own block and is not this number.)

### 6.2 Same-pool replay of the sampler pre-dedup (no engine)

| case | TS | distinct starts, old code | distinct starts, current code | recorded | merges old / current | same searched set |
|---|---|---|---|---|---|---|
| Ru | TS_cis | 58 | 65 | 65 | 521 / 514 | current code: yes; old code: no |
| Ru | TS_trans | 47 | 59 | 59 | 674 / 662 | current code: yes; old code: no |
| NHC | TS5RR | 113 | 136 | 136 | 366 / 343 | current code: yes; old code: no |
| NHC | TS5SS | 50 | 56 | 56 | 181 / 175 | current code: yes; old code: yes |
| CPA | TS-1-major | 16 | 16 | 16 | 52 / 52 | yes (current); old code: yes |
| CPA | TS-1-minor | BOUNDED: old code timed out at 3600 s (exit 124), no value | 119 | 119 | - / 295 | yes (current) |

**Dedup runtime and its share of the job's wall time** (the current code's replay of the sampler pre-dedup on the stored blocks, one process, 1 core, peak RSS of the replay in brackets; the share is replay time over the after job's wall, an upper bound for the in-run share):

| case | replay wall, current code | old code | share of job wall |
|---|---|---|---|
| Ru | 8.5 min (128 MiB) | 8 s (126 MiB) | 6.5 % of 130 min |
| NHC | 15.7 min (121 MiB) | 31 s (353 MiB) | **14.9 %** of 106 min |
| CPA | 17.0 min (111 MiB) | see 6.2 rows | **29.7 %** of the 57-minute first job |

Above about 10 % v0.10.5's scaling line applies (SPEC): NHC and CPA are above it.

### 6.3 Q-RT3: the four `in_gap` merges at the sampler pre-dedup (a TJ item)

`in_gap` = a merge whose largest displacement exceeds 0.507 Å but is below D = 0.781 Å, merged by the midpoint rule. None of the 40 merges at the ensemble dedup (Ru 7, NHC 20, CPA 13), none of the 18 at the minima dedups, and none of NHC's, CPA major's or Ru TS_cis's sampler merges is in gap; four sampler merges are:

| run / TS | merged-away start ← kept | displacement (Å) | moved atom | margin to D (Å) | RMSD (Å) | CREST ΔE (kcal/mol) | rank had it survived | last searched rank | kept partner searched |
|---|---|---|---|---|---|---|---|---|---|
| Ru TS_trans | crest:393 ← crest:82 | 0.517 | H (96) | 0.264 | 0.1234 | 2.985 | 30 | 10 (crest:145) | yes (rank 8) |
| CPA minor | crest:23 ← crest:17 | 0.526 | H (88) | 0.255 | 0.1209 | 0.167 | 17 | 10 (crest:11) | no (rank 14) |
| CPA minor | crest:27 ← crest:19 | 0.522 | H (72) | 0.259 | 0.1201 | 0.190 | 17 | 10 (crest:11) | no (rank 15) |
| CPA minor | crest:197 ← crest:11 | 0.549 | Br (82) | 0.232 | 0.1206 | 2.842 | 63 | 10 (crest:11) | yes (rank 10) |

Source of the ranks: the stored CREST block of each run (the run record keeps only the refusal count and the merge list, not the start order); a rank is the position among the distinct starts in CREST-index order, counting the merged-away start as if it had survived. The Ru rank 30 (crest:393) comes from the Ru TS_trans CREST block in the store (`crest_block_key` in the run record).

A merged-away start matters only if it would have been among the ten searched, in the sampler's order (CREST index). All four would rank beyond the tenth, so the merges did not change what was searched, and the lead's ruling (12-09 08:44Z) accepts them: no recompute. TJ's rule (Q-RT3) is that an `in_gap` merge is stop-and-report; this is the report.

**Per-member `initial_mode` of all 20 CPA re-searches** (slice 15's rule; read from the stored `ts_opt` payloads of the rerun; each re-search found exactly one negative Hessian mode, followed it and converged):

| pathway | start | source | steps | converged | rule | n_negative | forming_overlap_followed | forming_overlap_best | followed eigenvalue (Eh/Bohr²) | disposition |
|---|---|---|---|---|---|---|---|---|---|---|
| major | 1 | crest:0 | 4 | True | single_negative | 1 | 0.569 | 0.569 | -0.01851 | merged |
| major | 2 | crest:10 | 6 | True | single_negative | 1 | 0.569 | 0.569 | -0.01850 | kept |
| major | 3 | crest:11 | 2 | True | single_negative | 1 | 0.568 | 0.568 | -0.01848 | kept |
| major | 4 | crest:12 | 2 | True | single_negative | 1 | 0.568 | 0.568 | -0.01851 | merged |
| major | 5 | crest:19 | 2 | True | single_negative | 1 | 0.569 | 0.569 | -0.01857 | merged |
| major | 6 | crest:24 | 8 | True | single_negative | 1 | 0.569 | 0.569 | -0.01856 | merged |
| major | 7 | crest:31 | 15 | True | single_negative | 1 | 0.567 | 0.567 | -0.01841 | merged |
| major | 8 | crest:34 | 15 | True | single_negative | 1 | 0.567 | 0.567 | -0.01839 | kept |
| major | 9 | crest:38 | 5 | True | single_negative | 1 | 0.569 | 0.569 | -0.01851 | merged |
| major | 10 | crest:47 | 18 | True | single_negative | 1 | 0.566 | 0.566 | -0.01838 | kept |
| minor | 1 | crest:0 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01745 | kept |
| minor | 2 | crest:1 | 3 | True | single_negative | 1 | 0.742 | 0.742 | -0.01753 | kept |
| minor | 3 | crest:3 | 5 | True | single_negative | 1 | 0.743 | 0.743 | -0.01757 | kept |
| minor | 4 | crest:4 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01758 | merged |
| minor | 5 | crest:5 | 4 | True | single_negative | 1 | 0.744 | 0.744 | -0.01750 | merged |
| minor | 6 | crest:6 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01756 | merged |
| minor | 7 | crest:7 | 40 | True | single_negative | 1 | 0.747 | 0.747 | -0.01983 | kept |
| minor | 8 | crest:9 | 3 | True | single_negative | 1 | 0.743 | 0.743 | -0.01748 | kept |
| minor | 9 | crest:10 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01756 | merged |
| minor | 10 | crest:11 | 2 | True | single_negative | 1 | 0.742 | 0.742 | -0.01754 | merged |

### 6.4 Merges that differ only in a hydrogen

Merges whose largest displacement is a hydrogen (sampler / ensemble): ru-after TS_cis 281 / 1; ru-after TS_trans 506 / 3; cpa-after TS-1-major 35 / 3; cpa-after TS-1-minor 221 / 4; nhc-after TS5RR 215 / 9; nhc-after TS5SS 105 / 2. Their structures are on the advisor's page (NHC's only on TJ's private page). Singleton parts made by the fail-safe guard are the recorded `uncertain_atoms` of each TS (per-event pairs and distances are not in the run record).

The ADR-0044 > 0.05 kcal/mol flags: the column in 6.1 counts the ensemble merges an energy gate at 0.05 kcal/mol would have refused. At the sampler pre-dedup the block records CREST energies (sampling-level): the largest CREST energy difference of a merged pair and the count above 0.05 are in `checks/per-ts-table.json`.

### 6.5 Oracle comparison on the real runs (evidence, not a gate; TJ Q-O1 B)

iRMSD 0.2.0 (`irmsd compare --inversion off`, CLI only via `ETA_RXNCAT_IRMSD`, exit codes only, its stderr never read) against eta's pair RMSD (the pairing, reference graph = the seed's perceived bonds plus the forming pair) on the final TS geometries of every ensemble-dedup merge pair and every pair of kept members, run through the line. spyrmsd is not run: every one of these graphs exceeds its 5,000-automorphism cap. Molalign is out of scope.

| run | TS | pair kind | pairs | iRMSD exit != 0 | median eta RMSD (Å) | median iRMSD (Å) | largest |eta - iRMSD| (Å) | eta says same / iRMSD < 0.125 Å |
|---|---|---|---|---|---|---|---|---|
| cpa | TS-1-major | kept-kept | 6 | 0 | 0.4369 | 0.4369 | 0.0000 | 0 of 6 / 0 of 6 |
| cpa | TS-1-major | merge | 7 | 0 | 0.0000 | 0.0000 | 0.0000 | 7 of 7 / 7 of 7 |
| cpa | TS-1-minor | kept-kept | 10 | 0 | 1.3445 | 1.3445 | 0.0000 | 0 of 10 / 0 of 10 |
| cpa | TS-1-minor | merge | 6 | 0 | 0.0000 | 0.0000 | 0.0000 | 6 of 6 / 6 of 6 |
| nhc | TS5RR | merge | 10 | 0 | 0.0016 | 0.0186 | 0.0252 | 10 of 10 / 10 of 10 |
| nhc | TS5SS | merge | 10 | 0 | 0.0000 | 0.0000 | 0.0000 | 10 of 10 / 10 of 10 |
| ru | TS_cis | kept-kept | 1 | 0 | 2.8014 | 2.3228 | 0.4786 | 0 of 1 / 0 of 1 |
| ru | TS_cis | merge | 1 | 0 | 0.0000 | 0.0000 | 0.0000 | 1 of 1 / 1 of 1 |
| ru | TS_trans | kept-kept | 3 | 0 | 2.2631 | 2.2987 | 0.1239 | 0 of 3 / 0 of 3 |
| ru | TS_trans | merge | 6 | 0 | 0.0000 | 0.0000 | 0.0032 | 6 of 6 / 6 of 6 |

Per-pair values are in `checks/oracle-real.json` (numbers only). A kept-kept pair that iRMSD calls the same structure (below 0.125 Å) while eta keeps both is a finding for TJ; the table's last column counts it.

## 7. Open items for TJ

1. **RT-10 for NHC.** Both NHC pathways kept one member at the gate level: 10 starts searched per pathway, all relaxed onto the seed's basin and merged (merge RMSD about 0.0016 Å and 7×10⁻⁶ Å). K1's ensemble value is the seed's own. Whether that is a finding about NHC or about the search cap is open.
2. **Search-cap coverage.** Every pathway reached `max_research` (10): CPA major 16 distinct starts, CPA minor 119, NHC TS5RR 136, TS5SS 56, Ru TS_cis 65, TS_trans 59. Starts beyond the tenth in CREST order were never searched.
3. **CPA's pick defect** is fixed by slice 15 on CPA only (ADR-0101, interim; TJ replaces it in v0.11.0). NHC and Ru keep the old pick.
4. **proline_N.** Carried as open from the lead's list (not examined in this slice).
5. **Dedup share of wall time (a v0.10.5 item, no action in v0.10.4):** NHC 14.9 % and CPA 29.7 % of job wall, above the 10 % scaling line; the question for v0.10.5 is a pre-filter before the pairing (6.2).

## 8. Promotion

The mission names "promotion A/B/C" without defining them in the repository; stated plainly, TJ's choices are: **A** promote the ensemble candidates of all three cases (Ru and CPA with `ts_review/`; NHC numeric files only) to `tests/fixtures/v0.10.4/` after the member confirmations; **B** promote only the cases and members TJ confirms, leaving the rest as candidates; **C** promote none and keep v0.10.4's ensemble runs as evidence. Nothing is promoted by a seat.

