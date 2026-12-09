---
intent: 'eta v0.10.4: first a structure-identity gate that fails any undeclared X–H change in minima and TSs at every optimisation level (metal–heavy contacts recorded, not gated), with breaking_bonds wired into plans; then sampled conformer ensembles (openconf/CREST) for the shipped Ru case, and CPA/NHC per TJ, re-measured side by side with the single-conformer v0.10.1–v0.10.3 values.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0016, ADR-0025, ADR-0027, ADR-0035, ADR-0036, ADR-0042, ADR-0044, ADR-0047, ADR-0049, ADR-0050]
---

# SuperPRD: eta v0.10.4 — Structure Identity Gate, then Conformer Ensembles

**Draft rev 0, architect, 2026-12-05.** Planning only: nothing compiled, nothing committed.

- **Code base read:** every code fact below was read at **`c9ac49c`** (the v0.10.3 release, branch
  `feature/eta-rxncat-v0.10.3`, not yet pushed) with `git show c9ac49c:<path>`. Resolve re-derives each
  cited symbol at the real base. Where the code differs, the code wins and the difference is a finding.
- **Version:** 0.10.3 → **0.10.4**. Numbering (lead, 12-05): .5 charged (+ the metal bond rule + G-E),
  .6 Ir, .7 Pd, .8 Yu, .9 Ni, .10 Rh. Older drafts in `drafts/` use the old numbers.
- **Compile timing:** after the v0.10.3 push, which waits on TJ's approval of ADR-0094. Branch
  `feature/eta-rxncat-v0.10.4` comes from the v0.10.3 release sha at compile (lead's plan). TJ's answers to
  Q-I1, Q-I2, Q-I3 and Q-I5 are needed **before compile**; Q-I4 is needed by the verdict slice.
- **Lore:** `lore_refs` are all CANON and binding. Two of them are **amended** by this draft (ADR-0035 and
  ADR-0047, the "connectivity is reported only" clauses), and ADR-0044 is amended if Q-I2 = A. Each
  amendment is a new PROPOSED ADR for TJ's `/hyper-lore-approve`. Context only (PROPOSED, not binding;
  obeyed anyway): ADR-0074 (topology audit), ADR-0078 (frozen atoms), ADR-0082 (openconf failure policy),
  ADR-0083 (GW-1 species without SMILES), ADR-0085 (`same_chemistry`), ADR-0087/0088 (CREST),
  ADR-0092 (seeds-only builds no table), ADR-0093 (node E), ADR-0094 (per-TS overlap threshold).
- **ADR-0094 dependency (flagged, per the brief):** nothing here changes ADR-0094's wording. One thing
  **depends** on it: its two-sided stop rule covers "every measured geometry of that TS". Sampled ensemble
  members are new measured geometries of Ru's two TSs, so how the rule applies to them needs TJ's reading.
  That is **Q-I3**. Nothing is assumed.

### TJ decisions (verbatim; binding). Cite by date/time, never by queue id.

| Id | When (12-05) | Text (verbatim) | Effect here |
|---|---|---|---|
| H transfers | ~21:15Z | "Many of the failed TSs were do to a hydrogen transfer. This is not part of the reaction. Some minima were also hydrogen transfers. We need to ensure the chemical structure between the SI structures and the output structures are the same." | Part 1: the identity gate (Checklist 1). |
| Q-S1 | ~21:20Z | "It can be in V0.10.4 but it was also caught in minimum so not only transition states but minimum should be checked for this as well" | The gate covers minima **and** TSs, metal minima included. An undeclared X–H change fails with a named reason. |
| Q-S2 | ~21:20Z | "i: record, don't gate (Rec)" | New metal–heavy-atom contacts are recorded and shown on every Phase 3 page, never gated. Ru TS_cis's Ru–C33/C40/N25 contacts pass. |
| Q-S3 | ~21:25Z | "This is a acidic proton transfer. It's kind of being stabilized by both the nitrogen and the oxygen. I don't think this transfer changes anything." | NHC TS5RR's H86 O69→N85 under UMA is a **recorded override**: v0.10.2 stands as shipped. Whether such a move becomes a declarable, allowed move is **Q-I1**. |
| b1 | ~21:05Z (kept after the ~21:10Z correction) | "For more accurate delta and delta delta G energies we likely need more conformations." / "A missing conformer can make or break a energy berrier and/or selectivity" | Part 2: sampled ensembles, Ru re-measured side by side with the single-conformer numbers (CPA/NHC per Q-I2). One real CREST run on Ru is measured first (M-1). |
| Go | 23:58Z | start v0.10.4 now; only the v0.10.3 push waits on ADR-0094 | This draft. |
| Standing | culture, memory | MIT/BSD core; engines may be copyleft (subprocess only); verified DOIs only; any ΔG cites Grimme 2012 (doi 10.1002/chem.201200497); every paper cited in README References and re-cited in tutorials; Phase 3 is TJ's, structures on a page first; never promote; clean room (never open Eta_Scripts/nMap); never read `spec/archive/` or `tests/candidate_outputs/`; one TJ review batch per version | SR-1…SR-8 (Slice rules). |

### TJ questions opened by this draft (one row each to `<seat>`, tag `question-for-tj`)

| Id | Decision | Options | Recommended | Needed by |
|---|---|---|---|---|
| **Q-I1** | Is an acidic proton shared between two **declared active** heteroatoms a declarable, allowed move? (NHC TS5RR: H86, O69 and N85 are all declared active atoms; under UMA H86 ends on N85.) | **A:** yes, declared per TS: an optional `allowed_h_moves: [[H, X, Y]]` on the TS (case.yaml + plan template). H, X and Y must all be declared active atoms; X and Y must be N, O or S (never a metal, never C). The H may sit on X or Y at any comparison; every member records where it ended. NHC declares `[86, 69, 85]`. **B:** no declarable move. The gate fails TS5RR, and NHC carries TJ's 12-05 override as a named, per-case waiver that the page shows; the next case with the same motion needs a new waiver. **C:** no move, no waiver: re-run NHC and accept K1 `missing`. | **A.** It writes TJ's 21:25Z judgement down as a rule with tight limits, and it is visible on the page. Ru's N75–H79 → Ru has no declared active atom and a metal acceptor, so it still fails under A. | compile (slice 01 scope) |
| **Q-I2** | Which shipped cases get sampled ensembles in v0.10.4? Measured offline (Checklist 3.4): CPA's largest graph has **65,536** H-included automorphisms (under the 100,000 cap: it can be sampled today); NHC's two TSs have **1,990,656** (capped: a sampled NHC TS stops `dedup_capped`; heavy-atom only it is **192**); Ru uses heavy-atom dedup already (**32**). | **A:** Ru + CPA + NHC, with a heavy-atom dedup **fallback** for a non-metal graph only when its H-included count is over the cap (today such a graph always fails, so no shipped result can change). Amends ADR-0044 (CANON). **B:** Ru + CPA, no dedup change; NHC stays single-conformer and is labelled so. **C:** Ru only (metal-only re-measure). | **A.** TJ's b1 reason applies most to NHC: its sign gate K1 is a ΔΔG‡ between two TSs, and both are single conformers. The fallback is small, cannot change any shipped number, and copies the metal path that already ships. CPA's minima carry a feasibility risk either way (Checklist 3.5; M-2 measures it). | compile |
| **Q-I3** | ADR-0094's stop rule (≥ 0.05 below every reaction-mode overlap, ≥ 0.03 above every non-reaction overlap, "over every measured geometry of that TS") was written for measured seeds. A sampled Ru ensemble measures up to 11 geometries per TS. How does the rule apply to them? | **A:** to every member **inside the Boltzmann window** at a gated level (the members that set G). A member below the 0.35 threshold is excluded as today (`gate_failed:identity`). A window member that passes the threshold but breaks either margin is stop-and-report, as ADR-0094 says. Members outside the window are recorded only. **B:** to every searched sample; any break stops the run. **C:** to the seed only; members face the threshold alone. | **A.** It keeps ADR-0094's purpose (no threshold sits inside the measured spread of the structures that set the result) without stopping a run on a high-energy member that contributes nothing. This is a reading of ADR-0094's wording, so it is TJ's. | compile |
| **Q-I4** | Owed answer (i): how today's one-conformer gates could mislead, per shipped case (Checklist 4.1). What do the shipped v0.10.1–v0.10.3 results say meanwhile? | **A:** keep the shipped verdicts. The v0.10.4 verdict adds, to each case's tutorial and the README status, the ensemble value beside the single-conformer value for every gated row and a sentence on what moved. **B:** mark the shipped verdicts provisional now (a docs-only change on main before v0.10.4 lands). **C:** no note. | **A.** The shipped labels already say "single-conformer" (v0.10.3 slice 05). The measured shift is better evidence than a provisional flag written before the measurement. | verdict |
| **Q-I5** | Owed answer (ii): does conformer coverage belong in the validation itself (Checklist 4.2)? | **A:** record and show, never gate: each node records sampler, pool size, starts searched, `max_research` saturation, members in window, and whether the lowest-G member is the seed. The page flags a gated row whose ensemble value moved by more than its gate margin, or whose ensemble hit `max_research`. **B:** gate a coverage criterion (e.g. no lower member in the last k searches). **C:** nothing new. | **A.** A coverage gate needs a convergence threshold with a source, and there is none yet (lesson c). The records make the later gate possible: v0.11.0's TS validation with human verdicts is where such a threshold can be measured. | compile (decides the record fields) |

## 1. Introduction & Goals

v0.10.3 shipped the Ru case. TJ's Phase 3 found that several failed Ru structures had an unwanted
hydrogen transfer, minima as well as TSs, and that eta never compared those outputs with the SI
structures' chemistry. He also asked for conformer ensembles, because a missing conformer can decide a
barrier or a selectivity. v0.10.4 does both, in that order. The gate must exist first: an ensemble
multiplies the number of optimised structures, and each one needs the same identity check.

### Goals (each gated in §8)

- **G1 Identity gate.** Every optimised minimum and TS member, at every optimisation level, is compared
  with its SI structure's chemistry. An undeclared X–H change fails with a named reason. Metal–heavy
  contacts are recorded and shown. Declared forming and breaking bonds are exempt. `breaking_bonds`
  reaches the plans.
- **G2 Shipped cases re-checked.** The promoted outputs of CPA, NHC and Ru are re-checked offline against
  the rule. A re-run of each shipped seeds-only plan under the gate shows the expected change and no other.
- **G3 Ensembles.** Ru (and CPA/NHC per Q-I2) run with sampled conformers at the UMA level. Each gated
  value is reported beside its single-conformer value. Every kept member passes the identity gate.
- **G4 Answers owed to TJ.** (i) and (ii) are answered with evidence (Q-I4, Q-I5).

## 2. Confidence Mandate

**6/10 overall: 8/10 for part 1, 5/10 for part 2.**

- Part 1 reuses `same_chemistry` (ADR-0085), which already detects every transfer the rule must catch. On
  the shipped outputs it finds exactly the cases TJ named (Checklist 2). The work is wiring, records and
  two CANON amendments.
- Part 2 has never run on a Ru complex: neither openconf nor CREST has seen one (M-1, M-2). The CPA minima
  are two-component ion pairs, and sampling them is unproven (Checklist 3.5). Walls are estimates from
  seeds-only runs.
- What raises it: M-1 to M-4 measured before compile, and TJ's answers to Q-I1 to Q-I3.

## 3. Scope

### In scope

1. The identity rule as one function, used at every comparison (minima, TS seed vs SI, TS samples, refine
   levels that re-optimise), with closed reason codes and records.
2. `breaking_bonds` on the TS template binding (omitted at empty), and `case check` cross-checking the
   case's forming/breaking bonds against each plan's template.
3. Removing the blanket "metal minimum is record-only" branch for X–H changes (species.py ~594).
4. `allowed_h_moves` (if Q-I1 = A).
5. Heavy-atom dedup fallback for over-cap non-metal graphs (if Q-I2 = A).
6. New **ensemble** plan files beside the shipped seeds-only plans; case comparison rows side by side.
7. Coverage records (Q-I5 = A).
8. Heavy runs: the shipped seeds-only plans re-run under the gate; the ensemble runs; one Phase 3 batch.

### Out of scope

- Any change to `perceive_bonds` or its cutoff (ADR-0074's one perceiver; the metal bond rule is v0.10.5).
- G-E (per-bond direction, breaking-bond share): v0.10.5. This release only carries `breaking_bonds` to
  the plans; no gate reads it except the identity rule's exemption.
- Ensembles at the GFN2 optimisation level. The GFN2 plans stay seeds-only and report-only (ADR-0047). UMA
  ensembles get the plans' existing GFN2 single-point refinement per member.
- Charged species, any new case, any window change. Any window change is TJ's.
- Changing the shipped fixtures under `tests/fixtures/v0.10.{1,2,3}/`. They are history and must re-dump
  byte-equal.
- A coverage gate (Q-I5 = A records only).

## 4. User Stories (Atomic)

1. As TJ, when a minimum or TS ends with a hydrogen on a different atom than in the SI structure, the run
   fails that structure with a reason I can read (`identity_changed:h_count_differs`, and the moved H with
   its old and new atoms), and the review page shows it.
2. As TJ, when a ligand atom moves onto the metal, the page shows the new contact with its distances at
   the SI geometry and the output, and the run does not fail.
3. As TJ, the page for each gated quantity shows the single-conformer value and the ensemble value side by
   side, the number of conformers behind it, and whether the lowest one was the seed.
4. As a builder, a TS template declares its breaking bonds in the plan, and `case check` refuses a plan
   whose bonds differ from the case's.
5. As a case author, an acidic proton shared by two declared active heteroatoms can be declared once
   (Q-I1 = A) and is recorded wherever it ends.

## 5. Technical Specifications

### Checklist 1 — The identity gate

**1.1 What exists at `c9ac49c` (verified; paths under `src/eta_rxncat/`).**

| Fact | Where | What it means |
|---|---|---|
| One perceiver: RDKit `DetermineConnectivity` (radii sum + 0.45 Å; each H takes one bond, to its nearest atom) | `mapping/report.py:17` `perceive_bonds` | Unchanged. An H→metal transfer shows as an H with a metal parent. |
| One identity rule: `same_chemistry` → `exact`, `h_relabel` or a reason (`heavy_bonds_differ`, `h_not_single_parent`, `h_count_differs`, `protected_h_moved`); `ignored_pairs`, `protected_atoms` | `orchestrator/topology_audit.py:63` | A transfer always changes two heavy atoms' H counts, so `h_count_differs` catches it. The rule exists; it is not applied where TJ needs it. |
| Minima: audit vs the declared graph (SMILES via `declared_bonds_from_smiles`, or the species' own `bonds`). `report_only = self.spec.bonds is not None and contains_metal(start.symbols)`; excluded only when `topology_policy == "gate" and not report_only` | `orchestrator/species.py:572-614` (594) | A metal minimum is always record-only (v0.10.0 M-3), and the Ru plans are `topology_policy: report` anyway. So the Ru GFN2 int4atrans transfer (N75–H79 → Ru) was kept. |
| TS seed: `chemistry_check` vs `perceive_bonds(seed.start)` (the SI geometry) runs **only** `if seed_checks:` | `orchestrator/ts_ensemble.py:700-706`; default `False` at :634 and :1063 | The scheduler's main path never passes it; only `orchestrator/ts_fallback.py:464` sets `seed_checks=True`. |
| TS reference on the main path = the seed's **own end point** (`seed_bonds = perceive_bonds(seed_final)`) | `ts_ensemble.py:711` | A transfer during the seed's search becomes the reference. Every sample is then judged against a wrong graph. |
| Samples: `chemistry_check(final, seed_bonds, pairs, protected)` excludes `connectivity_changed` **always** (not only under `seed_checks`) | `ts_ensemble.py:911-926` | Sample-vs-seed is already gated; seed-vs-SI is not. |
| Refine: `same_chemistry` computed only for H relabelling; a `None` rule is not a failure; audits are "R4: a record, no gate" | `orchestrator/refine.py:666-704` | A re-optimising refine level can transfer an H silently. (All shipped refine levels are `single_point`, so no shipped geometry comes from refine.) |
| GFN2 core-only member gate: `mode_count`, `active_core`, `forming_overlap`, `forming_in_phase` | `orchestrator/scheduler.py:208-245` `member_gates_for` | No structure check (ADR-0047 CANON: "connectivity … reported, not gated"). |
| `breaking_bonds` declared in `CaseStructure` | `casestudy/models.py:163` | `TSTemplateBinding` (`core/run_plan_models.py:166-215`) has `forming_bonds` only, so plans never receive it. `casestudy/check.py` does not cross-check any bond list against the plans. |
| CANON lore | ADR-0035 ("connectivity is reported only"), ADR-0047 (GFN2: "connectivity … reported, not gated") | Gating TS connectivity **amends both**. |

**1.2 The rule (one function, `identity_check`, in `orchestrator/topology_audit.py`).**

Inputs: element symbols; the **reference graph** R; the **found graph** F; the declared `forming` and
`breaking` pairs; `allowed_h_moves` (Q-I1); `protected` atoms (forming-bond atoms + active atoms, as
today).

1. **Reference.** R is always the **SI structure's** graph: the SMILES graph for a SMILES minimum (as
   today), the species' perceived graph for a `perceived_graph` minimum, and `perceive_bonds(template
   start)` for a TS. Never the seed's own end point. (The seed's end-point graph stays the reference for
   face, orientation and dedup, which are not identity checks.)
2. **Exempt pairs.** Forming and breaking pairs are removed from both graphs (today only forming is).
3. **Metal–heavy pairs are recorded.** A pair of two non-H atoms where at least one is a metal (the
   `contains_metal` set: Z 21–30, 39–48, 57–80, 89–112) is removed from both graphs before the check and
   listed in the record as `metal_contacts_formed` / `metal_contacts_lost`, with both distances (TJ Q-S2).
   **Metal–H pairs are not exempt:** an H that moves onto a metal fails.
4. **Heavy-heavy (non-metal) pairs.** A difference fails `heavy_bonds_differ`, **except** in a minimum under
   `topology_policy: report`, where it is recorded as today (no behaviour change for non-H changes).
5. **X–H.** `same_chemistry` on what remains. `exact` and `h_relabel` pass (a relabel is not a transfer:
   ADR-0085). `h_count_differs`, `h_not_single_parent` and `protected_h_moved` **fail, whatever
   `topology_policy` says** (TJ: "We need to ensure the chemical structure … are the same").
6. **Declared X–H pairs.** An H that is in a declared forming or breaking pair is left out of the
   single-parent check and the H counts (it legitimately has zero or two partners). Today such an H fails
   `h_not_single_parent`. No shipped case has one; Ir (v0.10.6, Ir–H breaking) will. A unit test covers it.
7. **Allowed H moves (Q-I1 = A).** For each declared `[H, X, Y]`, H on X or on Y counts as one state: H is
   relabelled to its reference parent before step 5, and the record names where it ended (`h_move: H86
   O69→N85`). It applies at every comparison (seed vs SI, sample vs SI, refine).

**Named reasons** (closed list, one code per failed structure; the record also lists the moved H with
its reference and found parents):

| Code | When |
|---|---|
| `identity_changed:h_count_differs` | An H changed heavy parent (a transfer). |
| `identity_changed:h_not_single_parent` | An H with zero or two partners after the exemptions. |
| `identity_changed:protected_h_moved` | A forming/active H was relabelled. |
| `identity_changed:heavy_bonds_differ` | A non-metal heavy bond changed (gate policy, or any TS). |

Where it fires:

| Where | Today | v0.10.4 |
|---|---|---|
| Minimum member, every opt level, after optimise and after each push | audit; metal record-only; X–H follows `topology_policy` | X–H **always** gates (member excluded with the code); metal–heavy recorded; non-metal heavy follows `topology_policy`. The metal record-only branch keeps only the metal–heavy part. |
| TS seed, every opt level (UMA and GFN2) | vs SI only under `seed_checks` (fallback path only) | always vs SI; a fail stops the seed: `seed:identity_changed:<reason>` (beside today's `seed:gate_failed:*`). The ts_fallback path keeps `seed_checks=True` for its other checks (clash, pre-relax). |
| TS sample (pre-relax and final) | vs the seed's end graph, `connectivity_changed` | vs SI (same rule); the code becomes `identity_changed:<reason>`. Under `seed_checks` the pre-relax check is unchanged. |
| Refine `single_point` | no new geometry | inherits the opt-level member's verdict (nothing to check). |
| Refine re-optimising (`ts_refine` and any opt kind) | record only (R4) | the refined row fails `identity_changed:<reason>`. A refine level stays report-only (ADR-0047); the value is withheld with a reason, never gated. |

**1.3 Records (omitted at defaults: every committed record re-dumps byte-equal).**

- `SpeciesAudit`, `TSSampleAudit` and the seed identity gain optional `identity_reason`, `h_moved:
  [[H, ref_parent, found_parent]]`, `metal_contacts_formed/lost: [[i, j, d_ref, d_found]]` and `h_move`
  (Q-I1). All are omitted while empty.
- `topology.csv` gains no column. A new optional summary table `identity.csv` (`node_id, level_id,
  member_index, role, verdict, reason, h_moved, metal_contacts`) is written only when non-empty, as
  ADR-0093 did for `node_energies`. RunData shows the metal contacts per structure on every Phase 3 page
  (Q-S2).
- `test_dump_stability` re-dumps 74 `plan.json`, 27 `run_data.json`, 82 `scheduler_run.json` and 24
  `summary.json` committed files (`tests/unit/test_dump_stability.py:43`). All must stay byte-equal. A
  new field that appears at its default is a slice-01 failure, not a re-pin.

**1.4 `breaking_bonds` into plans.**

- `TSTemplateBinding.breaking_bonds: list[pair]`, omitted from the dump while empty, so every existing
  `plan_sha256` is unchanged (the ADR-0074 pattern).
- The plan binder validates it like `forming_bonds` (sorted, in range, disjoint from forming).
- `casestudy/check.py` gains one finding, `plan_bonds_differ:<structure>`: a TS's `forming_bonds` and
  `breaking_bonds` in `case.yaml` must equal those of its template in every plan of the case.
  - CPA's shipped plans declare no breaking bond while CPA's `case.yaml` declares `[[0, 1]]`. This finding
    would fail the shipped CPA case. So the finding applies to plans that declare `breaking_bonds`, and
    to every **new** plan. The shipped seeds-only plans stay byte-equal, and their exemption is listed in
    the case SOURCES.md.
  - Resolve may instead rule that the CPA plans gain the key (a plan-sha move with every downstream pin).
    The draft recommends the exemption; it is a lead ruling, not TJ's.

**1.5 What happens to the record-only metal branch.** It narrows. Metal–heavy changes stay record-only
(Q-S2); X–H changes in a metal minimum now gate. The Ru plans' `topology_policy: report` no longer shields
an X–H change: TJ's 21:15Z words name minima explicitly.

**1.6 Proposed ADR (TJ lore):** "Structure identity gates X–H at every optimisation level; metal–heavy
contacts are recorded." It amends ADR-0035 and ADR-0047 (TS connectivity was report-only) and the PROPOSED
ADR-0074/0085, and narrows v0.10.0's M-3. Evidence: Checklist 2.

### Checklist 2 — Re-check of every shipped case (offline, done in this planning)

Command: `.venv/bin/python <home>/.cache/eta-rxncat-tmp/v0104-arch/recheck.py` (cwd = the main checkout, read
only; every input read with `git show c9ac49c:`), **exit 0**. Output:
`<home>/.cache/eta-rxncat-tmp/v0104-arch/recheck.out`. It applies rule 1.2 (steps 2–5; no allowed moves) to
every promoted structure: the review bundle's optimisation last frames and frequency geometries, and every
`ts_review/*.xyz`. 30 checks, **26 pass and 4 fail**, and all 4 failures are NHC TS5RR.

| Case (fixtures) | Structure | Promoted outputs checked | Verdict | Notes |
|---|---|---|---|---|
| CPA (v0.10.1, bundle `2b0dc111…`) | A-1, B-1 | bundle opt + frequency (B-1 frequency only) | **PASS (exact)** vs the SMILES graph | The run's atom order is AddHs order; the SI file's graph_key equals the SMILES graph_key for both (`graph:4baf115c2207`, `graph:b4ff70eee85c`). |
| CPA | TS-1-major, TS-1-minor | bundle ts_search last frame + frequency | **PASS (exact)** | Breaking C0–C1 still perceived at the TS. CPA has no ts_review xyz and no promoted GFN2-plan geometry. |
| NHC (v0.10.2, bundle `2604a492…`) | M4, R2 | bundle opt + frequency | **PASS (exact)** | |
| NHC | TS5SS | bundle (UMA), `uma/ts_review` UMA `516cecf6…` and GFN2-refine `48290b3a…` | **PASS (exact)** | |
| NHC | **TS5RR** | bundle ts_search + frequency (UMA), `uma/ts_review/TS5RR.t1.uma.m0.xyz` `69cb4870…`, `uma/ts_review/TS5RR.t1.gfn2_alpb_toluene.m0.xyz` `53c92eea…` | **FAIL `h_count_differs`** (−O69–H86, +N85–H86) ×4 | TJ's recorded override (Q-S3, 21:25Z). The refine row is a single point at the UMA geometry, so it inherits it. **Passes under Q-I1 = A** with `[86, 69, 85]`. |
| NHC | TS5RR, GFN2 plan | `gfn2/ts_review/TS5RR.t1.gfn2.m0.xyz` `3b43d03a…` | **PASS (exact)** | H86 stays on O69 under GFN2 (as v0.10.2 recorded). |
| Ru (v0.10.3, bundle `b3aba1b2…`) | int4atrans, TS_trans, TS_cis | bundle + 4 `uma/ts_review` xyz | **PASS (exact)**, 9/9 | TS_cis records +Ru0–N25, +Ru0–C33, +Ru0–C40 (Q-S2: recorded, not gated). Matches v0.10.3 slice 05's 8/8 X–H check (`exec0103-05/hcheck.out`). |

**What a re-run under the gate would change** (the shipped fixtures themselves never change; they re-dump
byte-equal):

| Plan | Change | Gated rows affected |
|---|---|---|
| NHC `uma.plan.yaml` | TS5RR seed fails `seed:identity_changed:h_count_differs` → TS5RR `failed`. Under Q-I1 = A (NHC plan gains `allowed_h_moves`; a new plan sha) it passes and records `h_move: H86 O69→N85`. | K1 (sign) → `missing` without Q-I1 = A. K3/K4 reported rows likewise. |
| Ru `gfn2.plan.yaml` | int4atrans GFN2 member (kept today, `topology_changed:spectator_formed`, report policy) → excluded `identity_changed:h_count_differs` (N75–H79 → Ru). int4atrans GFN2 goes `failed`. | None: K1g is already `missing` (both GFN2 TSs failed), and K2g/K3g were dropped in v0.10.3. |
| Ru `uma.plan.yaml`, CPA both plans, NHC `gfn2.plan.yaml` | No verdict change expected. Records gain metal-contact entries (Ru TS_cis). | None. |

**Phase 3 for this part:** the identity E2E (slice 02) produces new candidate outputs. They join the
version's one Phase 3 batch (slice 05), with structures on a page first (TJ is travelling). The page
leads with the NHC TS5RR panel (Q-I1 outcome) and the Ru GFN2 int4atrans exclusion with its H79 distances.

### Checklist 3 — Conformer ensembles

**3.1 What exists.** Minima: `ConformerOptions` (`conformers/options.py:61`), sampler `openconf` (default)
or `etkdg`, window 6.0 kcal/mol, dedup 0.125 Å, `max_automorphisms` 100,000. TSs: `TSEnsembleOptions`
(`core/selectivity_models.py:201`), sampler `openconf` (default, frozen-pose), `etkdg` or `crest`
(opt-in, ADR-0087), `max_research` 10, window 3.0 kcal/mol (ADR-0044 CANON), dedup 0.125 Å. Every shipped
case plan is `seeds_only_bool: true` at both the species and the ensemble level. The summary G of a node is
the Boltzmann G of its ensemble; its E is the lowest-G member's E (ADR-0093).

**3.2 Samplers per case (UMA level only; GFN2 plans stay seeds-only).**

| Case | Minima | TSs | Notes |
|---|---|---|---|
| Ru | int4atrans: openconf (the only minima sampler for a metal: ADR-0082 never falls back for a metal). Never run on a Ru complex → **M-2**. | openconf frozen-pose (default) **and** CREST GFN-FF (`sampler: crest`), as two plans, both measured. CREST never run on Ru → **M-1**. | If openconf fails on int4atrans (`openconf_failed:<code>`), the minimum stays seeds-only with the reason recorded and shown (stop-and-report first; no silent fallback). |
| NHC (Q-I2 A) | M4, R2: openconf | openconf + CREST | TS dedup needs the fallback (1,990,656 > 100,000). |
| CPA (Q-I2 A/B) | A-1, B-1: openconf **if M-2 shows it handles a two-component ion pair**; else seeds-only, labelled | openconf + CREST | A-1 and B-1 are dot-SMILES complexes (catalyst + substrate; B-1 is an ion pair). A conformer generator that places each fragment alone gives meaningless relative poses. |

**3.3 Frozen sets for TS sampling.** The shipped `constrained_core` of each template, unchanged:
Ru `[0, 1, 94, 95]` (Ru, alkylidene C, both ethene C), NHC `[3, 69, 71, 85, 86]` (the forming C3/C71 and
the O69/N85/H86 proton site), CPA `[0, 1, 2, 5, 7, 10, 13, 31]`. CREST receives them via `$fix` as today:
every conformer is Kabsch-placed, reset to the seed's frozen atoms, and checked before use (ADR-0087).
**Change:** that start check uses the identity rule of 1.2 against the SI graph. So a CREST or openconf
start that already moved an H is dropped before any engine time is spent, with its reason counted.
NHC's frozen set holds H86 at the seed's position, so members inherit the seed's protonation.

**3.4 Dedup feasibility (offline, done).** Command: `.venv/bin/python
`<home>`/.cache/eta-rxncat-tmp/v0104-arch/automorph.py`, **exit 0** (output `automorph.out`). Each SI graph
perceived by eta. The H-included count = |Aut(heavy graph labelled by element + H count)| × ∏ nH!, checked
against eta's own `permutations_and_atoms` where ≤ 200,000 (all equal).

| Case | Structure (atoms) | H-included | Heavy-only | Sampled today? |
|---|---|---|---|---|
| CPA | A-1 (123) | 32,768 | 64 | **yes** (< 100,000) |
| CPA | TS-1-major / minor (123) | 65,536 | 64 | **yes** |
| CPA | B-1 (123) | 65,536 | 64 | **yes** |
| NHC | M4 (58) / R2 (46) | 41,472 / 48 | 24 / 8 | **yes** |
| NHC | TS5RR / TS5SS (104) | **1,990,656** | 192 | **no**: `dedup_capped` (the sampler's own table on the no-forming graph has the same count, so ADR-0092's uncaught raise applies too) |
| Ru | int4atrans, TS_trans, TS_cis (100) | 1,719,926,784 | **32** (16 with the forming bond) | **yes**: a metal graph uses heavy-only already |

**Plainly:** without a dedup change, Ru and CPA can be sampled and NHC cannot. CPA's 65,536 permutations
× 123 atoms are about 64 MB per table and cost about 65k Kabsch fits per comparison: fine, but resolve
times one comparison (M-5).

The Q-I2 = A fallback: in `permutations_and_atoms`, if a non-metal graph's H-included count exceeds
`max_automorphisms`, use the H-suppressed (heavy-only) path the metal branch uses, and record
`dedup_atoms: heavy_only_fallback` on the ensemble. The same applies in the sampler's own table (fixing
ADR-0092's latent uncaught raise). Any graph under the cap is unchanged, so no shipped result can move.

**3.5 Windows and caps (no new window; every value is an existing default or comes from measurement).**

- TS: `energy_window_kcal_mol` 3.0 (ADR-0044), `rmsd_dedup_angstrom` 0.125, `max_research` from M-1/M-3 so
  that each job's projected wall fits its timeout (v0.10.0 R6-M5 method: timeout = 2 × projection). Default
  10. A smaller value is a sizing choice, recorded, and saturation is shown (Q-I5).
- Minima: window 6.0, dedup 0.125, `openconf_max_out` from M-2 (the preset's default unless the wall
  does not fit).
- Any change to a gate window is TJ's (lesson c). This draft proposes none.

**3.6 Boltzmann and E.** Node G = the ensemble Boltzmann G (log-sum-exp with degeneracy, the summary's
existing meaning). Node E = the lowest-G member's E (ADR-0093). Ru's K5 (ΔΔE‡, sign) therefore compares
the lowest-G members of TS_cis and TS_trans, while K1 (ΔΔG‡) compares ensembles. The page says so for K5.

**3.7 Sanity check: no kept member breaks the identity gate.** This is why the gate comes first.

1. In-run: every member passes rule 1.2 before it can be kept. Excluded counts are recorded by reason.
2. After the run, offline: slice 05 re-applies the rule with an independent script to every kept member's
   final geometry, from the store and the bundle, and expects 0 failures. A failure is stop-and-report
   (it means the in-run check was bypassed).

### Checklist 4 — Owed answers

**4.1 (i) How today's one-conformer gates could mislead, per shipped case.** The general mechanism: a
missing lower-G conformer of a **reactant** raises a barrier; a missing lower-G conformer of a **TS**
lowers it; a ΔΔG‡ between two TSs moves by the difference of their missing stabilisations.

| Case | Gated rows (single-conformer value; gate) | How it could mislead |
|---|---|---|
| CPA v0.10.1 | K1 ΔG‡ 27.27 in [21.9, 28.4]; K2 ΔG_r −6.38 in [−10.7, −5.2] | K1 sits **1.13 kcal/mol under its upper edge**. A lower A-1 conformer raises it toward a fail; a lower TS-1-major lowers it. K2 sits 1.18 under its upper edge. A-1 and B-1 are flexible two-component complexes, where one conformer is least likely to be the lowest. |
| NHC v0.10.2 | K1 ΔΔG‡(RR−SS) +3.48, sign (literature +5.34) | A flip needs a TS5SS conformer ≥ 3.5 kcal/mol lower than any TS5RR one. That is unlikely but possible for 104-atom TSs with a tert-butyl, a tolyl methyl and several aryl rotors. The two TSs differ in where the acidic proton sits (Q-S3), which a sampled ensemble also probes. |
| Ru v0.10.3 | K1 ΔΔG‡ +5.35, sign; K5 ΔΔE‡ +2.42, sign; K2 ΔG‡ 15.92 in [14.4, 20.0] | K5's margin is the smallest (2.42). TS_cis's relaxed structure pulled a ligand aryl onto Ru (the three recorded contacts). A TS_cis conformer without that contact may be higher or lower, so K1 and K5 could move either way. K2 sits **1.52 above its lower edge**: TS sampling lowers it, minimum sampling raises it. |

**Recommended (Q-I4 A):** keep the shipped verdicts; v0.10.4's verdict puts the measured ensemble value
beside each gated single-conformer value in the tutorials and README status.

**4.2 (ii) Does conformer coverage belong in the validation itself?** Yes as evidence, not yet as a
gate (Q-I5 A). Records per node and level: `sampler_used`, pool size, starts searched, `max_research`
reached (bool), members kept / in window, `lowest_is_seed_bool`, and identity exclusions by reason. Page
flags: a gated row whose ensemble value differs from the single-conformer value by more than the row's
margin, or whose TS hit `max_research`. A coverage gate needs a sourced convergence criterion; v0.11.0
(TS validation with human verdicts) is where it can be measured.

### Checklist 5 — Gates side by side

- **New case rows, old rows untouched.** Each re-measured case gains an ensemble plan (e.g.
  `plans/uma.ens.plan.yaml`) and mirrored comparison rows: Ru K1e, K2e, K5e (and K3e/K4e/K6e reported);
  CPA K1e/K2e; NHC K1e. Each copies its single-conformer row's literature value, gate kind and window
  **exactly** (a `case check` finding if a mirrored row's gate differs). The shipped rows and their plans
  are byte-equal; slice 02's re-run regenerates their values under the gate.
- **Pass means:** each ensemble row passes or fails on its own value against the **unchanged** gate. The
  single-conformer row beside it is report context.
- **Stop-and-report (lesson d):**
  - an ensemble row fails where its single-conformer row passed;
  - any gated value moves by more than its margin (CPA 1.5; sign rows: a flip);
  - a kept member fails the offline identity re-check;
  - an ADR-0094 margin breaks under Q-I3;
  - openconf fails on a metal species.
  Each goes to the lead and TJ with the numbers. Never re-tune a window, never re-run for a better
  number (the never-re-run rule).
- **K1/K2/K5 (Ru):** both TSs at `min_forming_stretch_overlap: 0.35` per ADR-0094 at UMA, on every member.
  K2 window [14.4, 20.0] as TJ approved at v0.10.3 Phase 3. K5's E basis as 3.6.
- **CPA/NHC:** as shipped (windows CPA K1 [21.9, 28.4] and K2 [−10.7, −5.2]; NHC K1 sign).
- **PM numbers at non-stationary geometries** (CREST/openconf force-field energies, pre-relaxed starts)
  are labelled as such and never set a threshold or window (lesson a). CREST energies are never reported
  (ADR-0087).

### Checklist 6 — Cost (estimates; resolve replaces them with M-1…M-5)

Measured single-conformer walls (fixtures' junit/walls): Ru UMA plan 767.8 s (~12.8 min), Ru GFN2 plan
2294 s; NHC UMA 1031 s, GFN2 3583 s; CPA UMA 497.9 s, GFN2 574 s. Ru H-5 TS_cis P-RFO 8 min 20 s (161
steps), RSS 5271–5292 MiB. NHC UMA RSS 6798 MiB. CREST GFN-FF on the 94-atom Cu TS: 170 s CPU (v0.10.0
PM15).

| Work | Basis | GPU h | CPU h |
|---|---|---|---|
| Slice 02: re-run the 3 shipped UMA plans + Ru GFN2 plan under the gate | the walls above | 0.65 | 0.65 |
| Ru ensemble (UMA): 2 TS × (≤ 11 searches × ~8 min + pre-relax) + int4atrans (≤ ~20 opt + Hessian × ~3 min) | H-5 wall per search | ~4 | CREST ≤ 0.5 |
| NHC ensemble (Q-I2 A) | ~6 min per TS search; small minima | ~2.5 | CREST ≤ 0.5 |
| CPA ensemble (Q-I2 A/B) | ~3 min per TS search; minima per M-2 | ~1.5 | CREST ≤ 0.5 |
| GFN2 single-point refine per member | seconds to minutes each | — | ≤ 1 |
| Pre-compile measurements M-1…M-5 | below | ~0.3 | ~1.5 |
| Suites: ~6 slices × (2 full CPU suites + audit reruns) | v0.10.3 | — | ~10 seat-h |

**Total ≈ 9 GPU h and ≈ 15 CPU seat-h. 6 slices.** Each heavy job is split per case and, for Ru, per TS
node if its projection exceeds the job timeout. `--ram-mb` is admission only; the reservation is
max(7168, measured peak + 1 GiB) (lesson h): Ru 7168, NHC **7822 → `--ram-mb 7936`** (6798 + 1024), CPA
from its v0.10.1 `time.txt` or M-5. A CREST-in-plan job adds CREST's cap (M-1) to the UMA reservation
(v0.10.0 R6-H2).

### Checklist 7 — Measurements for resolve (before compile; heavy ones through the host line, verbatim rule in Appendix A)

| Id | What | Command shape | Decides |
|---|---|---|---|
| **M-1** | **One real CREST run on Ru** (TJ b1: measure first): CREST 3.0.2 GFN-FF on the UMA TS_cis and TS_trans saddles (`tests/fixtures/v0.10.3/ru-metathesis-martinez2022.uma/ts_review/TS_*.t1.uma.m0.xyz`), frozen `[0, 1, 94, 95]`, through eta's `conformers/crest_sampler.py` (a driver script in scratch that builds the `CrestRuntime` with `memory_max_mb`, calls the sampler, then eta's CREST start check, and writes the counts). CPU only. | `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job v0104-m1-crest-ru --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && ETA_RXNCAT_CREST=~/.local/share/eta-rxncat/crest/3.0.2/<binary> TMPDIR=<home>/.cache/eta-rxncat-tmp /usr/bin/time -v timeout 3600 .venv/bin/python <scratch>/m1_crest_ru.py'` | wall, peak RSS → CREST memory cap (⌈1.25 × peak⌉), conformers out, how many pass placement + the identity rule + clash, eta-distinct starts → `max_research`, timeouts. **A Ru start that moves an H, or a crash, is stop-and-report.** |
| **M-2** | openconf on every minimum to be sampled: Ru int4atrans (first metal run; GW-1 per-ligand bond orders), CPA A-1/B-1 (two-component), NHC M4/R2: pool size, `max_out`, failure code, and whether the fragments' relative pose is kept (CPA) | `hacf-host.py job run --job v0104-m2-openconf --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && timeout 3600 .venv/bin/python <scratch>/m2_openconf.py'` | which minima are sampled (3.2); `openconf_max_out` |
| **M-3** | openconf frozen-pose TS sampler on the Ru, NHC and CPA UMA saddles: samples out, identity-rule passes | same line, `--job v0104-m3-tsopenconf` | `max_research` per TS |
| **M-4** | One UMA P-RFO search from one M-1 Ru start (wall, RSS, steps, identity verdict) | `hacf-host.py job run --job v0104-m4-uma-ru --rig eta-rxncat-hacf --ram-mb 7168 -- bash -c '<hostcheck> && timeout 3600 uv run --no-sync python <scratch>/m4.py'` (no `--gpu`; the in-slot hostcheck does the GPU check) | per-search wall → job projections |
| **M-5** | Offline: time one CPA min-RMSD comparison with the 65,536-permutation table; NHC heavy-only fallback count (192) through the patched path in a scratch copy | a few seconds, no line | dedup cost |
| M-0 (done) | identity re-check (Checklist 2) and automorphism counts (3.4) | above | — |

### Requirements (by slice)

Slice DAG: 01 → 02 → (03 if Q-I2 = A) → 04 → 05 → 06. One feature at a time; one ledger writer.

**Slice 01 — identity gate (src).**
- R1 `identity_check` (1.2) with the closed reasons, the declared-X–H exemption (step 6) and
  `allowed_h_moves` (Q-I1 = A).
- R2 Minima wiring (species.py): X–H always gates; metal–heavy recorded; the metal record-only branch
  narrows (1.5).
- R3 TS seed vs SI on the main path; samples vs SI; reasons `seed:identity_changed:*` /
  `identity_changed:*`.
- R4 Refine re-opt levels: the named failure.
- R5 `breaking_bonds` (1.4) and `allowed_h_moves` on `TSTemplateBinding` + case.yaml, omitted at empty;
  binder validation; the `plan_bonds_differ` case-check finding.
- R6 Records (1.3) and the RunData/page panel for metal contacts and moved H.
- R7 Proposed ADR (1.6).
- Tests: each reason; the Ru int4atrans N75–H79→Ru pattern (min, metal, report policy → excluded); Ru
  TS_cis contacts (pass + recorded); NHC TS5RR without and with the allowed move; a declared X–H forming
  pair; CPA breaking exemption; h_relabel still passes.
- Mutation-check each guard. `test_dump_stability` byte-equal; `test_plan_compat_v090` and
  `test_no_embedding_plan` snapshots unchanged.
- Before writing touches, resolve **greps every reader** (lesson f) of `SpeciesAudit`, `TSSampleAudit`,
  `seed_identity` and `forming_bonds`. Seen at c9ac49c: `core/run_plan_models.py`,
  `core/selectivity_models.py`, `orchestrator/{species,ts_ensemble,ts_fallback,refine,reporting,
  scheduler}.py`, `review/export.py`, `casestudy/{models,check}.py`, `orchestrator/run_plan.py` (binder).

**Slice 02 — identity E2E (heavy).** Re-run the shipped seeds-only UMA plans (CPA, NHC with Q-I1's
declaration, Ru) and the Ru GFN2 plan under the gate. Expected per Checklist 2: CPA and Ru UMA values
equal to the shipped ones to the existing tolerance; NHC TS5RR passes with `h_move` recorded (Q-I1 = A);
Ru GFN2 int4atrans excluded `identity_changed:h_count_differs`. Anything else is stop-and-report.
Candidates → `tests/candidate_outputs/` (candidates-only commit, ADR-0027). The Phase 3 batch waits for
slice 05.

**Slice 03 — dedup fallback (Q-I2 = A only).** 3.4's fallback in `permutations_and_atoms` and in the
sampler's table, with `dedup_atoms` recorded. A unit test at an over-cap toy graph; NHC TS count 192
through the real path. Amending ADR (ADR-0044).

**Slice 04 — ensemble plans and case data.** New ensemble plan files (UMA; openconf and CREST variants for
TSs; minima per M-2). Mirrored comparison rows (Checklist 5), with the `case check` finding that their gates
equal their originals. Coverage records (Q-I5 = A). Tutorial sections stating sampler, counts and the
side-by-side table (with blanks for slice 05). SOURCES: CREST citation (Pracht, Grimme et al.; verified
DOI) and openconf as already cited.

**Slice 05 — heavy ensemble E2E + Phase 3.** Jobs per case (and per Ru TS if needed), sized by M-1…M-4.
The offline identity re-check of every kept member (3.7). Phase 3 batch to TJ, structures first:
- the identity panel from slice 02;
- per gated row, the single-conformer and ensemble values;
- each gated TS member list (ν, overlap vs threshold, metal contacts, h_move) with confirm/reject (Q-C8);
- coverage flags;
- promotion A/B/C.

**Slice 06 — verdict.** CHANGELOG [0.10.4], README status + Roadmap (Planned → Built keeps citations),
tutorials per Q-I4, DISCREPANCIES, the proof, and `test_dump_stability` COUNTS after promotion.

### Slice rules (every slice SPEC carries these)

- SR-1 Host: Appendix A verbatim. UMA `--ram-mb` = max(7168, peak + 1 GiB); GFN2 `--ram-mb 4096` in
  `MemoryMax=3G`; CPU suites `--ram-mb 4096`; no `--gpu`. In the main checkout always `uv run --no-sync`.
  `ETA_RXNCAT_XTB` set, or the xtb E2E silently skips.
- SR-2 Byte-neutral defaults. Every new field is omitted at its default. Count the byte-pinned and fresh-run
  snapshot tests before building (lesson e): `test_dump_stability` (74/27/82/24), `test_case_dump_pins`
  (`CASE_DUMP_SHA256`), `test_plan_compat_v090`, `test_no_embedding_plan`, and any `assert_json_close`
  user (5 files at c9ac49c). A pin that moves is a stop, not a re-pin.
- SR-3 Never read `spec/archive/` or `tests/candidate_outputs/`; verify candidates by sha.
- SR-4 Phase 3 is TJ's. Never promote; the operator copies; the lead blob-checks and commits.
- SR-5 Citations: every paper used is in README References and re-cited in tutorials; verified DOIs only.
- SR-6 No change to `perceive_bonds`, windows, or thresholds; any proposal is a TJ row.
- SR-7 Clean room: never open Eta_Scripts/nMap.
- SR-8 The never-re-run rule: a run without a value because of a bug may rerun after the fix under the
  same stop rules; never for a better chemistry result.

### Blast radius (hypothesis; resolve measures with `hyper_ledger.py impact`)

`orchestrator/topology_audit.py`, `orchestrator/species.py`, `orchestrator/ts_ensemble.py`,
`orchestrator/ts_fallback.py`, `orchestrator/refine.py`, `orchestrator/scheduler.py`,
`orchestrator/reporting.py`, `orchestrator/run_plan.py`, `core/run_plan_models.py`,
`core/selectivity_models.py`, `casestudy/{models,check}.py`, `review/{export,run_data}.py`,
`conformers/{_rmsd,crest_sampler,ts_sampler}.py` (slice 03/start check), the three case directories, and
tests.

### Contracts

- `identity_check(symbols, reference, found, *, forming, breaking, allowed_h_moves, protected) →
  IdentityVerdict(passed, reason, h_moved, metal_contacts, h_move)`. Pure; no I/O.
- Plan: `TSTemplateBinding.breaking_bonds`, `.allowed_h_moves` (omitted at empty).
- Records: as 1.3; `identity.csv` optional.

### Proposed lore (TJ via `/hyper-lore-approve`; seats never approve)

1. Identity gate ADR (1.6), amending ADR-0035 and ADR-0047.
2. Dedup fallback ADR (Q-I2 = A), amending ADR-0044.
3. Allowed H moves (Q-I1 = A) as part of 1, or its own ADR (resolve's choice).
4. Coverage records (Q-I5 = A): an ADR only if a record contract changes beyond additive fields.

## 6. Negative Constraints

- Never gate a metal–heavy contact (Q-S2). Never exempt a metal–H pair.
- Never use the seed's end point as the identity reference.
- Never change `perceive_bonds`, a window, or an ADR-0094 threshold.
- Never change a shipped fixture or a shipped plan's bytes.
- Never report, window or weight CREST or openconf force-field energies.
- Never let a sampled member into the Boltzmann sum without passing the identity rule.
- Never silently fall back from a failed metal sampler.
- No `--gpu`; no syncing `uv run`; never `--wait-s` above 3600.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| openconf cannot handle the Ru complex or the CPA ion pairs | M-2 first; seeds-only for that species, labelled; stop-and-report for Ru. |
| CREST on Ru transfers H or crashes (`$fix` drift up to 0.27 Å, ADR-0087) | M-1 first; the start check uses the identity rule; stop-and-report. |
| ADR-0094's stop rule trips on sampled members | Q-I3 settles the reading before compile. |
| Ensemble runs exceed host walls | per-node jobs, `max_research` sized by M-1…M-4, timeout = 2 × projection. |
| A new record field breaks byte pins (v0.10.3 slices 01–03 found three lists short) | SR-2; lesson e/f counts at compile. |
| NHC UMA RSS 6798 MiB near the reservation | `--ram-mb 7936`; a cap kill is stop-and-report. |
| Ensemble values fail a gate the single conformer passed | It is a finding, not a failure of the release: stop-and-report to TJ with both numbers. |
| TJ's lore approvals (2–3 ADRs) gate the push | batch them with the Phase 3 page (one TJ batch per version). |

## 8. Success Metrics

| Goal | Evidence |
|---|---|
| G1 | Unit tests for every reason and both exemptions; mutations caught; `test_dump_stability` byte-equal; the Ru int4atrans GFN2 exclusion and the NHC TS5RR outcome in slice 02's run. |
| G2 | Checklist 2's table reproduced by the auditor; slice 02's re-run values equal the shipped ones except the rows named in Checklist 2. |
| G3 | Ensemble rows computed for every case in Q-I2's scope; 0 kept members fail the offline re-check; the side-by-side table on the Phase 3 page; TJ's verdicts. |
| G4 | Q-I4 and Q-I5 answered by TJ and applied in slice 04/06. |

## Appendix A — Host queue rule (verbatim from `<home>/.cache/eta-rxncat-tmp/host-queue-rule.md`, sha256 `fb5c3831…eeb9`)

Full sha256 `fb5c38311d1753d98abb94891b885a8421fef36ba74e1191c84d4a460523eeb9`. Resolve re-copies the
file's then-current text into every heavy slice SPEC and brief (lesson g); if the sha differs, the file
wins.

```text
HOST QUEUE RULE (TJ 12-01 ~20:45Z; replaces "eta first" and the <seat> announcements, which RETIRE now):
Every heavy command goes through the shared first-come, first-served line. That covers GPU DFT/UMA runs, GFN2/xtb E2E batches, full `pytest` suites and copy tests:

    python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <short-name> --rig eta-rxncat-hacf --ram-mb <N> [--gpu] -- <command>

- `--rig eta-rxncat-hacf` is REQUIRED; without it the job ranks behind every rig.
- `--ram-mb` is the job's own peak. Admission needs MemAvailable >= max(6144, N + 2048) MB. To keep eta's floors, use these values:
  - UMA (8 GiB floor from v0.10.1, TJ C1 = A, 12-03): `--ram-mb 7168` (lead, 12-04: v0.10.1's T5 peak was 6770 MiB, so 6144 is too low). A cap kill or OOM is stop-and-report; never retry larger without a lead ruling. (Through v0.9.0 it was 12 GiB / `--ram-mb 10240`.) TJ's host rule (22:47Z, reserve_after_minutes = 60, until HACF v0.6.10): a head that can't fit exits 75 at --wait-s before any reservation, so it can't freeze the line. KEEP --wait-s AT THE DEFAULT 3600 OR BELOW, never above. On exit 75, re-submit; it's not a verdict. (The lead's 22:45Z submit-when-fits waiter is retired.)
  - DFT (8 GiB floor; still inside `systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0`): `--ram-mb 6144`;
  - DO NOT pass `--gpu` for now (lead, 21:23Z). The scheduler's GPU check refuses while ANY compute app is listed, and desktop graphics clients are always listed, so a --gpu job never starts and blocks the whole line. HACF is routing a fix. Until it ships, the host check inside the slot does the GPU check (eta engine PIDs only; record the desktop clients).
  - GFN2 (6 GiB floor; MemoryMax=3G scope): `--ram-mb 4096`;
  - full CPU pytest suite: `--ram-mb 4096`.
  Never lower a floor.
- Keep the host check as the evidence writer, run as the FIRST step INSIDE the slot and blocking: e.g. `-- bash -c '<hostcheck> && <engine command>'`, so a refusal stops the engine. Its heavy-process count must not block on the slot's own job; it runs before the engine starts. If it refuses inside the slot, report it; don't loop.
- In-slot heavy-process count (lead ruling 22:02Z): the shared line already serialises heavy jobs. IGNORE processes with elapsed time under 30 s, but record them. Still refuse on a long-lived (etime >= 30 s) heavy process. Memory floors and the "no other eta engine on the GPU" check stay strict.
- CPU-only suites (pytest, ruff, mypy; lead ruling 22:03Z): floor MemAvailable >= 6 GiB. Refuse on any foreign xtb, pyscf or GPU engine, or a foreign pytest using > 2 GiB RSS (re-ruled 22:10Z; there is NO time condition, because a long-running small tooling test can't affect correctness). Ignore smaller tooling pytests, and record them. NOTE (operator, 22:10Z): a job WAITING in the line is already a live process, so ps-based counts see it as "foreign heavy" while it only waits. That's why the narrow rules matter; job status's "non-cooperating" count has the same flaw (HACF fix due in v0.6.10).
- HOSTCHECK UPDATE (lead, 12-05 17:16Z; HACF v0.6.10 S0 is installed): inside the slot, read `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job status --json` and EXCLUDE every pid in its `cooperating_pids` (live queue tickets + the holder, with their ancestors and descendants) from the ps-based foreign-heavy count. Its `non_cooperating` list is also acceptable as the foreign source. Re-read it at each check (it's a snapshot). The narrow rules above still apply to what remains. Record the cooperating_pids you excluded in the evidence.
- Exit 75 = the host was busy past --wait-s (default 3600 s): retry later. It is NEVER a test verdict.
- Exit 3 = the in-slot host check refused: re-submit as for 75 (and wake the lead, not yourself). A timeout, cap kill or OOM is stop-and-report.
- Nested commands under a holder don't re-queue.
- See the line: `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job status`.
- Record the `job run` line and its exit in the proof. Everything else in the heavy-run rule stands: `timeout`, the capped scopes, and a cap kill being stop-and-report.
- VENV RULE (lead, 16:21Z 12-02): in the main checkout, ALWAYS `uv run --no-sync ...` (or `.venv/bin/python -m ...`), even where a slice oracle says plain `uv run`. A syncing `uv run` moves .venv to the no-extras numpy fork (2.5.5) and drops the engine extras. The only sync is `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`. Never uv in a worktree.
- WAKES: any run you leave in the background ends with `rig send <seat> "<what, exit>"` as its last line.
```
