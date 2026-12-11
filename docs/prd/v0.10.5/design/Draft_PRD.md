---
intent: 'eta v0.10.5: charged closed-shell species run end to end (open-shell stays refused), proven by a gas-phase Cl- + CH3Cl identity S_N2 E2E gated against a verified benchmark; the signed bond-motion TS identity check (G-E) that the S_N2 and the next metal cases need; and the v0.10.4 dedup follow-ups (mirror check on the pairing, pairing hard cases II, a pre-filter for dedup runtime, an import ban).'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0001, ADR-0003, ADR-0010, ADR-0014, ADR-0016, ADR-0019, ADR-0025, ADR-0027, ADR-0035, ADR-0036, ADR-0044, ADR-0047, ADR-0050, ADR-0094, ADR-0095, ADR-0097, ADR-0098]
---

# SuperPRD: eta v0.10.5 — charged closed-shell species, G-E, and the v0.10.4 dedup follow-ups

**Draft, architect, 2026-12-10.** Queue row `<queue-item>`. For the red team, then resolve.

- **Code facts:** read at `ee61631` (HEAD of `feature/eta-rxncat-v0.10.4`; its `src/` equals origin `main`
  `3a94d01`). Line numbers are at that sha. Where resolve finds the code differs at its base, the code wins
  and the difference is a finding.
- **Earlier work, re-derived, not copied:** the 12-01/12-04 charged drafts and red teams
  (`drafts/v0.10.4-precompile/`, old numbering), the Ir red team's G-E correction
  (`drafts/v0.10.5-precompile/RedTeam_Report_rev1.md`), v0.10.4's Phase 3 body
  (`docs/prd/v0.10.4/PHASE3_BODY.md`). Every rev 1 code citation was re-checked; all still hold except
  where §5.1 says otherwise.
- **No engine ran for this draft.** Measurements below are v0.10.4's committed numbers or resolve's to make.
- **Scratch:** `<home>/.cache/eta-rxncat-tmp/v0105-arch/` (the benchmark's text extraction only). Resolve
  re-derives and does not read it.

### TJ decisions that bind (verbatim where quoted; sources are the answer files and run log)

| Id | Text | Effect here |
|---|---|---|
| Q-J1 | "A: Neutral case gates (Rec)" | Charged closed-shell support lands in core; open-shell stays refused. |
| Q-X1 | "A: Gas-phase SN2 (Rec)" | The charged E2E is a gas-phase S_N2 with a verified benchmark. |
| Q-J6 | A: Parthiban 2001, printed numbers only | The benchmark. The PDF is in TJ's planning folder. |
| Q-J4 | A: additive `breaking_bonds`, signed reaction vector, per-TS threshold | G-E's content (ADR-0094 item 4, CANON). |
| Q-T1 | "Each bond must move right (Rec)" | G-E also checks each declared bond's direction, with a minimum share. |
| Q-T2 | C, "Per-TS (Ru rule)" | Each TS's share and threshold is set per TS by the Ru rule and **approved by TJ on a page before anything compiles on it**. |
| Q-D3 | "B: move it too" | The mirror/degeneracy check moves onto the v0.10.4 pairing, under its own ADR (ADR-0098 line 158). |
| Q-J2 | "B: 'Labile bond' declaration" | The metal bond rule's content. Placement is Q-K4. |
| v0.10.4 Phase 3 | TJ 12-09 ~16:45Z: "NHC accepted; search cap is fine, is it hard coded?" | RT-10 and search-cap coverage are closed (§3 Out). |
| Data rule | Q-D2 A / Q-E2 A | A © ACS paper: printed numbers only; no coordinates, no prose, no PDF or PDF file name in the repo. |

### TJ questions opened by this draft (rows to `<seat>`, tag `question-for-tj`)

| Id | Decision | Recommended | Needed by |
|---|---|---|---|
| Q-K1 | Where G-E is built. ADR-0094 item 4 (CANON) says "built in v0.10.7" (Pd), but the S_N2 here and Ir (v0.10.6) are form/break TSs that reach it first. | **A:** build it here (slice 02); a new PROPOSED ADR moves item 4's placement | compile |
| Q-K2 | The dedup pre-filter, with v0.10.4's numbers (§5.4) | **A:** rotational constants only; energy stays a recorded flag | compile |
| Q-K3 | The S_N2 literature window | **A:** sign + \|ΔE‡(UMA) − 13.61\| ≤ 3.0 kcal/mol, fixed before PM-C1 | compile (before PM-C1) |
| Q-K4 | The metal bond rule (Q-J2 B): here or with Pd | **A:** move it to v0.10.7, its first user | compile |
| Q-K5 | CF3 and other heavy terminal rotors in the free-rotor rule | **A:** no; the tests pin today's behaviour | slice 03 |

Row ids are in the hand-back and in `drafts/v0.10.5-charged/README.md`.

---

## 1. Introduction & Goals

**Problem.** eta refuses every charged node at bind (`orchestrator/run_plan.py:245` →
`_check_neutral_closed_shell`, `:398-404`, code `charged_run_not_supported_v080`). The engines below the
bind already carry charge, so the refusal is the only reason a charged closed-shell reaction cannot run.
Three later cases need charge or the TS check that comes with it: Ir (v0.10.6, +1 species, Ir–H breaking),
Yu (v0.10.8, charged follow-on steps), and the first form/break TSs (S_N2 here, Ir, Pd, Ni).

v0.10.4 also left five dedup follow-ups on the README Roadmap (lines 804-809): the mirror check is still on
the old automorphism RMSD with its 100,000 cap; the new pairing lacks unit tests for five hard shapes; the
pre-dedup costs 14.9 % (NHC) and 29.7 % (CPA) of a job's wall time; and copyleft RMSD tools are not banned
from `src/` by a test.

**Solution.**
1. Lift the bind refusal for charge ≠ 0 at multiplicity 1, with bind-time refusals for everything that is
   not yet charge-safe (open shell, neutral-only engines, charged sampling, charged candidates).
2. Build G-E (ADR-0094 item 4) for TSs that opt in by setting a per-TS share and threshold.
3. Prove 1 and 2 on real engines with a 6-atom gas-phase Cl⁻ + CH₃Cl identity S_N2 (charge −1), gated
   against Parthiban 2001's central barrier (13.61 kcal/mol).
4. The dedup follow-ups: the mirror check on the pairing (new ADR), hard cases II as unit tests, the
   pre-filter TJ picks in Q-K2, and the import ban.

**Audience.** TJ (Phase 3 page, lore), the red team and resolve, and later cases (Ir, Pd, Yu, Ni) that
build on these contracts.

**Not a catalyst-family case study.** The S_N2 uses the case harness and gets a tutorial and a page, but
the README lists it as an E2E for charged support, not as a v0.10.x family case.

## 2. Confidence Mandate

**Score: 6/10.**

Held up by:
- small, additive charged code with two rounds of red-team coverage (12-01 H-1…H-4, 12-04 H-1, L-2,
  L-4), all re-checked at `ee61631`;
- engines that already pass charge (UMA, eSEN, xtb, PySCF, CREST);
- a verified, like-for-like benchmark (gas phase, bottom of the well, 6 atoms);
- G-E's content already approved by TJ (Q-J4 A, Q-T1 A, Q-T2 C) and written in CANON ADR-0094 item 4.

Held down by:
- **G-E is new mode-pick semantics** in P-RFO and A2. Its share measure has no measured value on a
  converged saddle yet, and its first TJ approval (the S_N2's share and threshold) gates the compile.
- **UMA's anion barrier is unmeasured.** If PM-C1 is far from 13.61, the release has no
  literature-facing gate (Q-K3's stop rule).
- **The mirror move can change released numbers.** The pairing merges on RMSD plus a maximum displacement
  with a free-rotor rule; the old check is a plain 0.125 Å RMSD. PM-D2 must show zero changed decisions on
  the shipped minima, or TJ sees the changes.
- **The pre-filter must not change a single merge.** PM-D1 proves that offline on v0.10.4's six stored
  blocks.

Clarifying questions: Q-K1…Q-K5 above. Nothing else is open for TJ.

## 3. Scope

### In

| Item | Source | Slice |
|---|---|---|
| Charged closed-shell bind + refusals (C-1…C-8, §5.2) | Q-J1 A; 12-01/12-04 red teams | 01 |
| The uncaught `ConformerInputError` from `ts_sampler._anchor` becomes a recorded per-node outcome (C-8) | precompute carry (its cap half is closed, below) | 01 |
| G-E (§5.3) | ADR-0094 item 4; Q-T1 A; Q-T2 C; Q-K1 | 02 |
| The mirror/degeneracy check on the pairing, own ADR (§5.5) | Q-D3 B; ADR-0098 l. 158 | 03 |
| Pairing hard cases II as unit tests (§5.5) | README Roadmap | 03 |
| Import ban (§5.5) | README Roadmap | 03 |
| The pre-filter chosen in Q-K2, and the runtime replay (§5.4) | README Roadmap; v0.10.4 Phase 3 §6.2 | 04 |
| The S_N2 E2E: case dir, seed script, plans, tutorial, UMA + GFN2 runs, Phase 3 (§5.6) | Q-X1 A; Q-J6 A | 05 |
| Verdict (§5.8) | — | 06 |

### Out, with the reason

| Item | Why out |
|---|---|
| **Search-cap coverage (RT-10: NHC TS5RR/TS5SS kept 1 member)** | TJ closed it at v0.10.4 Phase 3: "NHC accepted; search cap is fine". `max_research` is a plan-settable `TSEnsembleOptions` field with default 10 (`core/selectivity_models.py:299`), which answers "is it hard coded?" (no). |
| **Capped σ** | Built in v0.10.0 (`thermo/rrho.py:184-189`, `capped_sigma`, reason `automorphism_cap`). |
| **The 100k-automorphism `ConformerInputError` in the TS dedup** | Gone: ADR-0098's pairing has no automorphism cap (`orchestrator/ts_ensemble.py:1442-1444`). The species `DedupCappedError` is already a recorded outcome (`species.py:975-976`). Only the `_anchor` error remains, and it is **in** (C-8). |
| **The metal bond rule (labile declaration, Q-J2 B)** | **Recommended out → v0.10.7 (Q-K4 A).** Since ADR-0095 item 3, metal–heavy contacts are recorded and never gated, so the failure Q-J2 B guarded against (a biaryl Pd···C change failing a gate) cannot happen today. The declaration would add opt-in gating that no v0.10.5 or v0.10.6 structure uses, and it would ship with no E2E. The CHANGELOG `[0.10.3]` Known issue says "planned with charged-species support, v0.10.5", so the move is TJ's call and the v0.10.5 CHANGELOG states it. |
| **The SI extractor (T12, Wang 2020 NHC)** | **Recommended out, stays backlog.** Nothing in v0.10.5 touches the NHC case; TJ already holds the pinned files and the tutorial gives the pins and page ranges. It is reproducibility tooling for one case, best built when an NHC release (v0.10.8) runs the NHC SI again. The lead cut it on 12-09 to "backlog v0.10.5"; the lead decides whether to add it as a separable slice (~2 h build, ~1 h audit, no `src/` change). |
| Open-shell runs; charged sampled TSs; charged graph-species sampling; charged enumeration; implicit solvent | Refused at bind with closed codes (§5.2). Fragment charges for samplers are a later design. |
| Mirror degeneracy for `perceived_graph` species | Today g = 1 and no mirror enumeration (`species.py:1043-1047`, `:1215-1218`). Without SMILES stereo, telling conformer chirality from configuration needs stereo perception from 3D, which is unsolved for metals. The new ADR states it as a known limit. |
| G-E weighting for three-centre steps (Ni RE, red team 12-05 C-1) | G-E is built as ADR-0094 item 4 words it (equal-weight signed vector) with the forming-only overlap recorded beside it. Ni (v0.10.9) measures its own components at its planning and asks TJ then. |

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As a user, I want a plan with charged closed-shell nodes to bind and run | A charge −1 / +1 multiplicity-1 plan binds and runs on fake engines; species and TS paths, barrier composition and reports carry the charge | P0 |
| US-002 | As a user, I want what eta cannot yet do with charge refused before any engine call, with a code that names the reason | The open-shell, neutral-only-engine, charged-TS-sampling, charged-graph-sampling and charged-candidate refusals fire at bind, each with its closed code (§5.2) | P0 |
| US-003 | As a maintainer, I want neutral plans unchanged | Every plan in the v0.9.0 digest-pin set and every shipped case plan keeps its `plan_sha256` and stage keys; the default suites pass with no byte pin moved | P0 |
| US-004 | As a user, I want a form/break TS judged on what it is: one bond forming while another breaks, each moving the declared way | A TS that declares `breaking_bonds` and sets its per-TS share and threshold is picked and validated on the signed vector, with each declared bond's direction and share checked; a TS that does not opt in (CPA's shipped `breaking_bonds [0, 1]`) is byte-unchanged | P0 |
| US-005 | As TJ, I want each per-TS share and threshold shown to me with its measured basis before anything compiles on it | The S_N2's values come from PM-C1's converged saddles by the written rule and go on a page; the compile waits for TJ's mark (Q-T2 C) | P0 |
| US-006 | As a user, I want charged chemistry proven against literature | The S_N2 central barrier on UMA passes the sign gate and Q-K3's window against 13.61 kcal/mol; GFN2 is report-only; every node has a G and an E | P0 |
| US-007 | As TJ, I want the mirror check on the same pairing as the dedup | SMILES minima use the pairing for chirality and mirror partners; no 100k cap; the new ADR is PROPOSED; PM-D2's replay shows zero changed decisions on shipped minima, or each change is on TJ's page | P1 |
| US-008 | As a maintainer, I want the pairing's hard shapes pinned by tests | Five unit tests (ML6 cage, BINOL-scale M/P, η5→η3 slip, μ-H bridge, CF3) each assert merge or keep, on rigid-frame moves where a fit must not absorb the move | P1 |
| US-009 | As a user, I want dedup to cost less than 10 % of a job's wall time | The Q-K2 pre-filter leaves every v0.10.4 merge list byte-identical on the six stored blocks and the replay share is below 10 % on Ru, NHC and CPA (or the measured share is reported to TJ) | P1 |
| US-010 | As a maintainer, I want copyleft or dev-only RMSD tools kept out of `src/` by a test | `irmsd` and `molalignlib` are in `FORBIDDEN_IMPORTS`; a separate test fails if `src/` imports `spyrmsd`, `rustworkx` or `networkx` | P1 |
| US-011 | As a user, I want a TS sampler fault on one node not to crash the plan | `_anchor`'s `ConformerInputError` becomes a recorded outcome of that TS node with its reason; the plan continues | P2 |

## 5. Technical Specifications

### 5.1 What exists at `ee61631` (re-derived)

**The bind refusal.** `bind_plan` calls `_check_neutral_closed_shell(plan.graph)` (`run_plan.py:245`),
which raises `PlanBindingError("charged_run_not_supported_v080", node.id)` for any component with charge
≠ 0 or multiplicity ≠ 1 (`:398-404`). The enumeration path keeps its own
`charged_run_not_supported_v070` (`ts_fallback.py:112-120`, CANON ADR-0050).

**Charge already flows below the bind:**
- UMA / eSEN (`_fairchem_bridge`), xtb (`--chrg/--uhf`), PySCF (charge and spin) and CREST pass it;
- the SMILES seed check compares charge and multiplicity (`conformers/generate.py:175-177`) and determines
  bonds at the declared charge (`:191`);
- stage keys carry charge and multiplicity (CANON ADR-0001);
- composition and barrier conservation sum charges (`run_plan.py` `_composition`);
- the case harness perceives graphs at charge 0 on purpose (connectivity only; `casestudy/check.py:114-127`).

**What is not charge-safe (each becomes a bind refusal in C-3…C-5):**
- `ts_sampler.py:407` determines bond orders with `DetermineBonds(mol, charge=0)` (doc `:385`);
- `openconf_sampler.build_openconf_mol` (`:477`) never reads `state.charge`: a metal-free fragment is
  determined at charge 0, a metal's ligands at 0/+1/−1 (`:481-515`). The 12-04 red team's probe: a charge
  −1 S_N2 complex as a perceived graph builds a **neutral radical** with no error (H-1, still true);
- `engines/mace.py:198-201` and `engines/rdkit_ff.py:97` are neutral-only.

**`graph_key(symbols, bonds)` has no charge** (`run_plan.py:395`). Two charge states of one graph in a plan
would share a pool key (12-04 L-2).

**G-E is not built.** v0.10.4 added `TSTemplateBinding.breaking_bonds`
(`core/run_plan_models.py:189-193`, `:211`), read **only** by the structure-identity exemption
(ADR-0095 item 7); its docstring says it is never read by "P-RFO's mode pick, the overlap, the distance
window or the in-phase check". It is keyed in `ts_opt` when non-empty (`orchestrator/ts.py:367-368`). The
mode pick is `optimize/prfo.py:93` (`forming_stretch`) and `:513` (`min_initial_overlap` 0.60); the overlap
gate is `thermo/ts.py:175-190` (`min_forming_stretch_overlap`, default 0.50). **The shipped CPA plan
`uma.ens.plan.yaml` declares `breaking_bonds [0, 1]`** and sets no per-TS threshold, so G-E must stay off
for it.

**The mirror check.** `conformers/degeneracy.py`: `conformer_chiral` (`:60-67`) and
`drop_mirror_partners` (`:77-102`) use `_mirror_rmsd` (`:51-57`), a SMILES automorphism table
(`graph_permutations`, capped at `max_automorphisms`) and `min_rmsds` against `rmsd_dedup_angstrom`.
`graph_achiral` (`:28-48`) inverts SMILES tetrahedral tags. Callers: `species.py:1043-1047`
(partners, SMILES species only) and `:1215-1218` (g). TS degeneracy is 1 (ADR-0036). The pairing is
`conformers/pairing.py` (`PairingGraph` `:274`, `pair_rmsd` `:682`, `same_structure` `:744`,
`free_rotor_hydrogens` `:872`).

**The import scan.** `tests/unit/test_package.py:44-58` `FORBIDDEN_IMPORTS`, scanned over `src/` only
(`:238`). `spyrmsd` and `rustworkx` are dev-only (`pyproject.toml:41-42`); `networkx` is transitive in
`uv.lock` (`:1360`). `tests/oracle/oracle_tools.py` imports spyrmsd (allowed: tests).

**The `_anchor` error.** `ts_sampler._anchor` (`:350-373`) raises `ConformerInputError` on a fragment
without a usable anchor (ETKDG path). `run_ts_ensemble` catches `EmbeddingFailedError` and
`OpenconfFailedError` (`ts_ensemble.py:992-997`) but not this; nothing in `orchestrator/` catches it on the
TS path (git grep: no hit in `scheduler.py`, `ts.py`, `ts_fallback.py`).

**Ledger impact** (`python3 .agents/scripts/hyper_ledger.py impact --files <the 13 files of §5.7>`):
nodes `eta_rxncat_conformers`, `_core`, `_openconf_sampler`, `_optimize`, `_scheduler`, `_selectivity`,
`_species_runner`, `_thermo`; blast radius adds `_casestudy`, `_cli`, `_crest_sampler`,
`_energetic_span`, `_engines`, `_enumerator`, `_integration`, `_mapping`, `_reporting`, `_review`,
`_store`, `_topology_audit`. Unmapped: none.

### 5.2 Charged closed-shell support (slice 01)

All additive. A neutral plan's `plan_sha256` and stage keys are byte-equal. Every refusal fires in
`bind_plan`, before any engine call.

| Id | Change |
|---|---|
| C-1 | `bind_plan` accepts charge ≠ 0 at multiplicity 1. Multiplicity ≠ 1 → `open_shell_run_not_supported_v0105:<node>`. `charged_run_not_supported_v080` is no longer raised by `bind_plan`; resolve decides whether the name stays listed as a closed code (it is an API). |
| C-2 | Engine capability at bind: a level whose engine cannot represent a node's charge or spin → `level_engine_neutral_only:<level>:<engine>:<node>`. Neutral-only today: `mace`, `rdkit_ff`. The capability is a frozen set beside the engine registry; it enters no key and no `plan_sha256`. |
| C-3 | A charged TS node that would run any TS sampler (ETKDG, openconf or CREST start placement through `ts_sampler`) → `charged_ts_sampling_not_supported_v0105:<node>`. Seeds-only charged TSs are allowed. |
| C-4 | A charged `identity: perceived_graph` species whose sampler is not seeds-only → `charged_graph_sampling_not_supported_v0105:<node>` (12-04 H-1). Charged SMILES species keep their formal charges through openconf and ETKDG; a unit test proves it. |
| C-5 | A plan with a `candidate` and any charged node → the existing `charged_run_not_supported_v070` (no new name). The enumeration path is unchanged. |
| C-6 | Two species in one plan with the same `graph_key` and different charges → `graph_key_charge_conflict:<node>:<node>` at bind (12-04 L-2). The key's digest never changes. |
| C-7 | Reports and the review export show each node's charge and multiplicity (additive fields only where absent today; resolve lists which). |
| C-8 | `_anchor`'s `ConformerInputError` in a TS ensemble becomes that node's recorded outcome `seed:no_anchor` (classified a template fault under ADR-0050's allow-list only if resolve confirms it is one; otherwise it stays a stop, recorded, and the plan continues). |

**Tests:** fake-engine bind + run of a charged plan (−1 and +1); each refusal with its code; a charged
SMILES species through openconf and ETKDG keeping its formal charge; C-6; C-8 on a fixture that has no
anchor; and **digest neutrality on the v0.9.0 digest-pin set plus every shipped case plan**.

**Lore:** one PROPOSED ADR: "charged closed-shell runs are supported; open-shell, charged sampling and
neutral-only engines are refused at bind".

### 5.3 G-E: the signed bond-motion TS check (slice 02; placement is Q-K1)

ADR-0094 item 4 (CANON) is the specification. This slice builds it and adds only what its words leave
open, each item below marked **(open)** for the red team.

1. **Opt-in.** A TS template uses G-E only when it declares `breaking_bonds` **and** sets both
   `min_forming_stretch_overlap` (per-TS threshold, exists) and a new `min_bond_motion_share` (per-TS
   share, new, 0 < x ≤ 1, omitted at `None`). Everything else is byte-unchanged, including CPA's shipped
   `breaking_bonds [0, 1]`.
2. **Signed reaction vector.** Forming pairs contract, breaking pairs extend, each pair's stretch vector
   unit-normalised, summed with equal weight, then normalised (ADR-0094 item 4's words).
   P-RFO's first-step pick (`prfo.py:513`) and A2's overlap (`thermo/ts.py:184`) use it in place of the
   forming stretch. The distance window and `forming_bonds_in_phase` stay forming-only (item 4).
3. **Per-bond direction and share (Q-T1 A, Q-T2 C).** For each declared bond, its first-order length
   change along the normalised imaginary mode, `Δr_i`. Direction: forming must shorten, breaking must
   lengthen (with the mode's overall sign fixed by the forming set). **(open)** Share:
   `|Δr_i| / max_j |Δr_j|` over the declared bonds. Each share must be ≥ the TS's
   `min_bond_motion_share`.
4. **Three-state direction (Ni red team H-1, 12-05).** A `|Δr_i|` below a noise band is `undetermined`,
   never a pass. The band is written into the ADR **before** any saddle is measured, by resolve from the
   analytic fixtures. **(open)** An `undetermined` bond fails the identity check with its own code.
5. **No perception required (Ir red team M-1).** G-E never requires the breaking bond to be perceived at
   the seed or the start; it reads the declared pairs only.
6. **Keys.** `min_bond_motion_share` is keyed in `ts_opt` when set (it changes the computed saddle via the
   pick). `breaking_bonds` is already keyed when non-empty. A plan that sets neither keeps every key.
7. **Records.** Every TS member, TS unit record and `ts_review` row records: the signed overlap, the
   forming-only overlap (always, for comparison), each bond's `Δr`, direction and share, and the threshold
   and share used (ADR-0094 item 5 extended).
8. **The setting rule** (Q-T2 C, ADR-0094 items 1–2): threshold = lowest measured signed overlap − 0.05,
   rounded down to 0.05; share = lowest measured share − 0.05, rounded down to 0.05; both two-sided (≥
   0.05 below every measured reaction value, ≥ 0.03 above every non-reaction mode's signed overlap). Each
   value goes on a page for TJ before anything compiles on it.
9. **Tests:** analytic-Hessian fixtures: a 6-atom S_N2-shaped form/break mode (passes), a "breaking-only"
   heterolysis mode where the forming bond does not move (fails on direction or share: the 12-04 H-3 case),
   a three-centre RE mode (records the forming-only and signed values; Ni's evidence), CPA's shipped plan
   unchanged (keys, records), and a GFN2 identity-core run reading the same options.

**Lore:** one PROPOSED ADR that extends ADR-0094 item 4: placement (v0.10.5, if Q-K1 A), the share
measure, the noise band, the opt-in rule and the records. TJ approves it.

### 5.4 The dedup pre-filter (slice 04; the choice is Q-K2)

**v0.10.4's numbers** (`docs/prd/v0.10.4/PHASE3_BODY.md` §6):

| What | Ru | NHC | CPA |
|---|---|---|---|
| Sampler pre-dedup replay, current code (old code) | 8.5 min (8 s) | 15.7 min (31 s) | 17.0 min (—) |
| Share of the job's wall time | 6.5 % | **14.9 %** | **29.7 %** |
| Sampler merges (both TSs) | 1,176 | 518 | 347 |
| Ensemble merges | 7 | 20 | 13 |
| Ensemble merges with \|ΔG\| > 0.05 kcal/mol (ADR-0044 flag) | 1 (0.088) | 2 (largest 0.219) | 0 |

- **An energy gate at 0.05 kcal/mol would have refused 3 of 40 ensemble merges**, each a pair the pairing
  calls one structure (displacements ≤ 0.032 Å). Their |ΔG| (0.088, 0.219) is thermal noise from soft
  modes, so energy cannot gate a merge.
- **At the sampler, merged pairs differ by up to 2.985 kcal/mol in CREST energy** (Ru TS_trans
  crest:393 ← crest:82; CPA minor crest:197 ← crest:11 at 2.842), both `in_gap` merges TJ accepted
  (Q-RT3). An energy skip at the sampler would need a threshold above ~3 kcal/mol inside an 8.7 kcal/mol
  window, so it would prune little. It would also be the first use of CREST energies by eta's own logic,
  which CANON ADR-0097 item 2 forbids ("never weighted, never windowed by eta and never thermo-used").
- **Principal moments of inertia** are invariant to rotation and atom order, cost O(n) per structure, and
  two structures the pairing merges must have nearly equal moments. A pair whose moments differ by more
  than a measured tolerance can be called different without pairing.

**The contract (any option):** the pre-filter only skips pairs it can prove different. Its gate is
**byte-identical merge lists on all six v0.10.4 stored sampler blocks and on the ensemble and minima
dedups**, replayed offline (PM-D1 before compile; slice 04 again). Its tolerance is set by a written rule
from PM-D1's measured largest relative moment difference over every merged pair (× 2), and a run that
would skip a pair the pairing merges is stop-and-report. The runtime target: replay share < 10 % on all
three cases; a miss is reported to TJ, not tuned.

**Options for TJ (Q-K2):** A (Rec) moments only; energy stays a recorded flag. B: moments, plus an energy
skip at the ensemble dedup only, on gated-level ΔG with a threshold of 0.5 kcal/mol (above 0.219 with
margin), never at the sampler. C: no pre-filter; profile and speed up the pairing itself (the 30–64× slowdown
against the old code, 8 s → 8.5 min on Ru and 31 s → 15.7 min on NHC, is not yet profiled), accepting the share if that fails.

### 5.5 Mirror check on the pairing, hard cases II, import ban (slice 03)

**Mirror check (Q-D3 B; own ADR).**
- `conformer_chiral` and `drop_mirror_partners` compare a conformer with the x-inverted image of itself or
  a partner through `PairingGraph` / `same_structure` (the seed-graph classes, proper rotations, all atoms,
  the max-displacement D and the free-rotor rule of ADR-0098), not through the SMILES automorphism table.
  The 100,000 cap no longer applies there (ADR-0098 l. 134 names it as one of the remaining tables).
- `graph_achiral` (SMILES tags) is unchanged; it decides whether g can be 2.
- `perceived_graph` species stay g = 1 with no mirror enumeration (§3 Out).
- **PM-D2 (before compile) and slice 03:** replay the old and new checks on every stored SMILES-species
  minima ensemble the shipped cases and Tier fixtures have. Any changed g or partner decision is
  stop-and-report; TJ sees each on a page, with the RT ln 2 = 0.41 kcal/mol it moves. Zero changes is the
  expected result.
- The run record states which mirror method ran (additive field, omitted at default only if resolve finds
  a way to keep old records byte-equal; otherwise the dump-pin moves are pre-ruled).

**Pairing hard cases II (unit tests only; `tests/unit/conformers/`).** Each builds coordinates in code,
applies a rigid-frame move that a fit must not absorb, and asserts merge or keep:

| Case | Asserts |
|---|---|
| ML6 near-spherical cage (octahedral, six equal ligands) | exactness: a ligand permutation is one structure; a 0.2 Å single-ligand displacement is kept apart at D |
| BINOL-scale M/P atropisomer pair | M and P are never merged (proper rotations only) |
| η5 → η3 ring slippage | slipped vs centred Cp is two structures |
| μ-H bridging vs terminal H | the bridge is two structures and the H is never a free rotor (contact test) |
| CF3 rotor | per Q-K5: A pins today's behaviour (120° = one structure by automorphism; 60° = two) |

**Import ban.** Add `irmsd` and `molalignlib` to `FORBIDDEN_IMPORTS` (they are copyleft and may only run
as pinned binaries, rig rule 12-07). Add a separate `DEV_ONLY_IMPORTS = {"spyrmsd", "rustworkx",
"networkx"}` scanned over `src/` only, so `tests/oracle/` keeps its spyrmsd import. Also scan `tests/` for
`irmsd`/`molalignlib`.

### 5.6 The S_N2 E2E (slice 05)

**Benchmark** (verified 2026-12-10 at Crossref and in TJ's copy of the article):
Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895–904,
DOI [`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000). © 2001 American Chemical Society; Crossref
lists no licence. Printed numbers only.
- Table 4, Cl rows: ΔH‡_cent **13.61** (W1′) and **13.61** (W2h); ΔH_comp 10.54 / 10.94; ΔH‡_ovr
  3.07 / 2.67. The text calls the computed values "bottom-of-the-well" (zero-point exclusive) and
  compares the central barrier (13.61) with experiment (13.66). So the quantity is **ΔE**, never G or H,
  despite the table's ΔH label (12-04 red team M-1).
- No coordinates come from the paper. Seeds are built by a recorded script.

**Case dir** `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/`, charge −1, multiplicity 1:

| Node | What | Seed |
|---|---|---|
| `cpx` | ion–dipole complex Cl⁻···CH₃Cl, `identity: smiles` `ClC.[Cl-]`, seeds-only | script, AddHs order: C₃ᵥ, C–Cl 1.8 Å, C···Cl⁻ 3.2 Å collinear |
| `ts` | D₃ₕ TS, `reactant_node_ids: [cpx]`, forming C–Cl(nuc), **breaking C–Cl(lg)**, core [C, Cl, Cl], per-TS threshold and share from PM-C1 (TJ-approved) | script: both C–Cl 2.3 Å, planar CH₃ |
| `cl`, `ch3cl` (optional) | separated reactants, for the complexation and overall rows | only if PM-C0 shows a monatomic `[Cl-]` species binds and runs (one atom, no vibrations) |

**Rows.**
- **Gate:** ΔE‡_cent(cpx → ts) on UMA, `energy: e` (ADR-0093 node E), sign + Q-K3's window.
- **Literature-only:** complexation and overall barrier (only if the separated nodes exist), shown beside
  13.61, 10.94 and 2.67.
- **Report-only:** every GFN2 value; any ΔG, which cites Grimme, S. *Chem. Eur. J.* **2012**, *18*,
  9955–9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497) for qRRHO.
- **Topology:** the TS's C–Cl (≈ 2.3 Å) exceed the C–Cl cutoff (2.23 Å); a seeds-only TS has no topology
  audit. The identity gate (ADR-0095) exempts both declared pairs. PM-C0 records the perceived graphs.

**What it exercises:** a charged bind; charged species and TS paths on UMA and GFN2; charge-conserving
barrier composition; G-E on a real saddle; the node-E row; the Phase 3 page with the Q-C8 TS table.

**Tutorial** `docs/tutorials/charged-sn2.md`: what eta supports with charge and what it refuses (each
code and why), gas-phase S_N2 energetics, the ΔE-vs-ΔH note, G-E in one paragraph, run verbatim by its
own offline fake-engine test.

### 5.7 Blast radius (hypothesis; resolve measures it at its base)

| Area | Files | Slice |
|---|---|---|
| bind + capability | `orchestrator/run_plan.py`, an engine-capability home beside `core/models.py`'s registry, reporting/export fields, unit tests | 01 |
| samplers | `conformers/ts_sampler.py` (C-3 reaches it at bind only), `conformers/openconf_sampler.py`, `conformers/generate.py` (C-4 tests), `orchestrator/ts_ensemble.py` (C-8) | 01 |
| G-E | `core/run_plan_models.py`, `core/ts_models.py`, `optimize/prfo.py`, `thermo/ts.py`, `orchestrator/ts.py`, `orchestrator/scheduler.py` (GFN2 core), `orchestrator/refine.py` (pass-through), review export | 02 |
| mirror, tests, ban | `conformers/degeneracy.py`, `conformers/pairing.py` (read-only use), `orchestrator/species.py`, `tests/unit/conformers/`, `tests/unit/test_package.py` | 03 |
| pre-filter | `conformers/pairing.py` or `conformers/dedup.py`, `orchestrator/ts_ensemble.py`, `orchestrator/species.py` | 04 |
| S_N2 + verdict | `tests/e2e/data/cases/sn2-…/**`, `tests/e2e/test_case_studies.py`, `docs/tutorials/`, `docs/prd/v0.10.5/**`, README, CHANGELOG, version files, `uv.lock` | 05, 06 |

### 5.8 Slices and sizes

| # | Slug | Work | Build h | Audit h | Heavy |
|---|---|---|---|---|---|
| 01 | charged-closed-shell | C-1…C-8, tests, ADR | 4 | 2 | none |
| 02 | signed-bond-motion | G-E (§5.3), fixtures, ADR | 5 | 2.5 | none |
| 03 | mirror-on-pairing | §5.5: mirror move + PM-D2 replay, hard cases II, import ban, ADR | 5 | 2.5 | CPU replay ≲ 0.5 h |
| 04 | dedup-prefilter | §5.4 per Q-K2; the six-block byte-identity replay and the runtime share | 4 | 2 | CPU replay ~1 h (old + new) |
| 05 | sn2-case-run | case dir, seed script, plans, SOURCES, per-case test, tutorial + offline run, UMA + GFN2 E2E, `case_ts_review.py`, bundle, `ACCEPTANCE_RESULT.json` (fail-closed; every node has a G and an E), Phase 3 row | 5 | 2 | UMA ≲ 10 min GPU; GFN2 ≲ 5 min CPU |
| 06 | verdict | version strings, CHANGELOG (Known issues: open-shell, charged sampling, graph-species mirror, metal bond rule moved), README (Planned → Built with Parthiban 2001 and Vásquez-Pérez 2026 cited), design export + sweep, scrub gate | 1.5 | 1 | none |

**Order:** 01 → 02 → 05 → 03 → 04 → 06. The S_N2 needs 01 and 02; running it third puts its Phase 3 page
in front of TJ while 03–04 build. 03 and 04 need nothing from 01–02.

**Totals:** ~24.5 build + ~12 audit ≈ **37 seat-hours**, < 0.5 GPU h, ~2 CPU h of replays. Resolve
pre-compile: ~3 h offline + PM-C1 (~15 min on the host queue).

**Can the dedup half ship alone?** Yes: 03 + 04 have no dependency on 01, 02 or 05. If Q-K1 or PM-C1 stalls
the charged half, the lead can order 03 → 04 first. Splitting into two releases costs one more verdict
(~2.5 h) and is the lead's call.

### 5.9 Measurements for resolve (before compile)

| Id | What | Shape |
|---|---|---|
| PM-C0 | Offline bind with a scratch C-1…C-6 prototype: the S_N2 plan binds; each refusal fires; whether a monatomic `[Cl-]` node binds; the perceived graphs of cpx and ts | `timeout 600 python3 <scratch>/pmc0.py --out <scratch>/pmc0` |
| PM-C1 | UMA and GFN2 at charge −1, with a scratch G-E prototype: cpx opt + FD Hessian; TS P-RFO from the seed + FD Hessian; forming-only overlap at step 0 and at the end; signed overlap; each bond's Δr, direction and share; ΔE‡_cent vs 13.61. **Sets the S_N2's threshold and share by §5.3 item 8 → TJ's page.** | `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job eta-pmc1-uma --rig eta-rxncat-hacf --ram-mb 7168 -- timeout 900 python3 <scratch>/pmc1.py --engine uma`; GFN2 with `--ram-mb 4096` |
| PM-D1 | Offline, on v0.10.4's six stored sampler blocks plus the ensemble and minima dedups: per merged pair, the relative difference of the principal moments; the fraction of compared pairs a moments filter would skip at the rule's tolerance; the projected wall time | CPU, through the host queue (a 17-minute replay is not a quick check) |
| PM-D2 | Offline: old vs new mirror check on every stored SMILES-species minima ensemble; count changed decisions | CPU |

**Stop and report before compile:** PM-C1's TS fails G-E at the rule's values or is not a first-order
saddle; |ΔE‡_cent(UMA) − 13.61| outside Q-K3's window; PM-D1 finds a merged pair the filter would skip at
any tolerance that also prunes > 50 % of pairs; PM-D2 finds a changed decision; any cap kill, timeout or
OOM (exit 75 or 3 = resubmit, per the host rule copied verbatim into SR-2).

### 5.10 Contracts

- **New closed codes:** `open_shell_run_not_supported_v0105`, `level_engine_neutral_only`,
  `charged_ts_sampling_not_supported_v0105`, `charged_graph_sampling_not_supported_v0105`,
  `graph_key_charge_conflict`, outcome `seed:no_anchor`, G-E's identity codes (direction, share,
  undetermined).
- **New fields:** `TSTemplateBinding.min_bond_motion_share`; G-E's record fields; the mirror method field;
  the engine-capability set.
- **Reused:** `breaking_bonds`, `min_forming_stretch_overlap` (ADR-0094), node E (ADR-0093), the pairing
  (ADR-0098), the case harness and `case_ts_review.py`.

### 5.11 Dependencies

- No new runtime dependency. The core stays MIT/BSD (ADR-0010, ADR-0014).
- Base: `ee61631` (resolve cuts `feature/eta-rxncat-v0.10.5` from it at compile).
- Compile waits on Q-K1, Q-K2, Q-K3, Q-K4, PM-C1 and **TJ's page mark of the S_N2 threshold and share**
  (Q-T2 C). Q-K5 is needed by slice 03 only.

### 5.12 Slice rules

SR-1 Publish (the scrub gate; the design export sweep of `.pdf`, `.xyz`, `.zip`, `_si_` names and home
paths), SR-2 Heavy runs (`host-queue-rule.md` verbatim: blocking host check, UMA ≥ 7168 MiB, no `--gpu`,
exit 75/3 = resubmit, timeout/cap kill/OOM = stop-and-report), SR-3 Candidates
(`tests/candidate_outputs/v0.10.5/`, committed alone, never promoted by a seat), SR-4 Lessons, SR-5
Process, SR-6 Clean room (never open Eta_Scripts/nMap; licence before any third-party code, recorded),
SR-7 Never read `spec/archive/` or `tests/candidate_outputs/`. Resolve copies them verbatim from v0.10.4's
compiled mission.

## 6. Negative Constraints

- **DO NOT** lift the open-shell refusal, allow charged sampled TSs or charged graph-species sampling, or
  change the enumeration path's charged refusal.
- **DO NOT** change any neutral plan's `plan_sha256` or stage key, the global 0.50 overlap, P-RFO's global
  `min_initial_overlap`, `perceive_bonds`, or thermochemistry.
- **DO NOT** turn G-E on for a TS that does not set both its per-TS threshold and share; CPA's shipped
  `breaking_bonds` stays identity-only.
- **DO NOT** set any per-TS threshold or share except by §5.3 item 8's rule from converged saddles, and
  never compile on one TJ has not marked.
- **DO NOT** use CREST energies in any eta decision (ADR-0097), or gate a merge on energy.
- **DO NOT** let the pre-filter or the mirror move change a merge, a g or a partner decision without TJ's
  page.
- **DO NOT** gate ΔG, ΔH or any GFN2 value against Parthiban; compare ΔE only. **DO NOT** take coordinates,
  prose or figures from the paper; never commit a PDF or a PDF file name.
- **DO NOT** add a runtime dependency, JS or a CSP change; never import `irmsd`, `molalignlib`, `spyrmsd`,
  `rustworkx` or `networkx` in `src/`.
- **DO NOT** run engines outside slice 05 and the PMs, or outside the host queue; no DFT.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never promote; never edit `PRDs/`.

## 7. Risks & Mitigation

| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-1 | The S_N2 forming-only overlap is below 0.50 and G-E's share measure misbehaves on a real saddle | medium | no gated TS | PM-C1 measures both before compile; stop-and-report; the analytic fixtures pin the measure |
| R-2 | UMA's anion barrier misses 13.61 by more than Q-K3's window | medium | no literature-facing gate | Q-K3's value fixed before PM-C1; stop-and-report to TJ, never re-tuned |
| R-3 | G-E's equal-weight vector fails Ni's three-centre RE (12-05 C-1) | medium (for v0.10.9) | Ni redesign later | forming-only overlap recorded beside the signed one; Ni measures and asks TJ at its planning |
| R-4 | The mirror move changes a shipped g or partner | low | released numbers move by 0.41 kcal/mol | PM-D2 before compile; each change to TJ |
| R-5 | The moment tolerance skips a real merge on a future case | low | duplicate kept (G_p lowered by RT ln 2) | byte-identity replay gate; tolerance × 2 over measured; a skipped-merge check stays in the tests |
| R-6 | The compile waits on TJ's page (Q-T2 C) while TJ travels to 12-12 | high | schedule | 03 + 04 can build first under a split compile (lead) |
| R-7 | Dump/record pins move for new record fields | medium | slice churn | fields omitted at default; pre-ruled pin moves listed by resolve |
| R-8 | A monatomic `[Cl-]` species does not run | medium | no complexation row | the gate needs only cpx and ts; separated nodes are optional |

## 8. Success Metrics

| Slice | Gate |
|---|---|
| 01 | Charged plans bind and run on fake engines; each refusal fires with its code; the digest-pin set and every shipped plan are byte-equal; suites green |
| 02 | G-E fixtures pass/fail as §5.3 item 9 says; CPA unchanged (keys, records); GFN2 core reads the options; suites green |
| 03 | PM-D2 replay: zero changed decisions (or TJ-marked); the five hard-case tests; the import tests; suites green |
| 04 | Byte-identical merge lists on all six blocks plus the ensemble and minima dedups; replay share < 10 % on Ru, NHC, CPA (or reported) |
| 05 | `case check` exit 0; seed pins match; UMA and GFN2 runs complete, every node has a G and an E; the TS passes G-E at the TJ-approved values; the UMA central-barrier row passes Q-K3; `ACCEPTANCE_RESULT.json` fails closed; the Phase 3 row carries the TS table |
| 06 | Version everywhere; CHANGELOG; README Planned → Built with verified citations; `publish_scrub.py` exit 0; design export swept |
