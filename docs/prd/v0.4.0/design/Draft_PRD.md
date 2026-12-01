---
intent: 'Eta-RxnCat v0.4.0: a clean-room conserved-core structure mapper (quaternion alignment, ordered keep/delete/alignment atom surgery and charge/spin-aware single-substituent grafting) that turns a reference TS plus a fragment into a mapped TS guess, proved on TJ''s TS1a_n to TS1b_n mapping.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0003, ADR-0004, ADR-0005, ADR-0007, ADR-0019, ADR-0023, ADR-0027]
---

# Draft PRD: Eta-RxnCat v0.4.0, Conserved-Core Structure Mapper (nMap Clean-Room Rewrite)

- **Author:** `<seat>` (model claude-opus-5-5). The decisions are TJ's (Thomas J. L. Mustard Ph.D.), quoted verbatim.
- **Row:** `<queue-item>`. **Date:** 2026-11-23.
- **Base:** provisional `c3506e6` (local main: v0.3.0 release `18c1d1c`, pushed and tagged, plus the HACF v0.6.2 upgrade). The lead's mission commit on main becomes Base.
- **Status of this draft:** COMPLETE for red team. TJ answered all six questions (`<queue-item>`, via operator rows `<queue-item>` and `<queue-item>`).
- **Inputs:**
  - `PRDs/Eta-RxnCat_Living_Master_Plan.md` lines 42–43 (authoritative, TJ Q1 "A"): "`v0.4.0` — Conserved-Core Structure Mapper (`nMap` Clean-Room Rewrite) *(Can run in parallel with `v0.3.0`)*" and "`PR #9 (feat/core-mapper)`: Implement quaternion Kabsch alignment, ordered `keep`/`delete`/`alignment` atom surgery, and charge/spin-aware single-substituent grafting." Also line 11 (Hypothesis 1, "within ~0.1 Angstrom RMSD"), line 20 (the `mapping/` module boundary) and lines 45–47 (v0.5.0 needs a "mapped substituent" in Human Fixture 3).
  - `PRDs/Eta-RxnCat-v0.4.0.zip`, reference only (TJ Q2 "B"), sha256 `6214b5e1a25f85a9efc6117f5d97ec7f7aa2db2c5a8a4098ea390fb5c48a0b62` (measured). Read from a scratch copy.
  - TJ's 5-tier suite (`<planning>`), Tier 3 mapping "M1" (TS1a_n → TS1b_n), and the architect's assessment `<planning>` §d.
  - The repo at v0.3.0: `AtomMappingSpec` and `TemplateGeometry` (`core/models.py`, `core/graph.py`, ADR-0005), `thermo/_geometry.py` (SVD Kabsch), `optimize/` (`frozen_atom_indices`), `docs/prd/PLAN_DISCREPANCIES.md` (PD-008), CHANGELOG [0.3.0] known issues, `spec/compiled/architecture.yml`.

## Decisions

### TJ decisions for v0.4.0 (verbatim)

| # | Question | TJ | Meaning in this draft |
|---|---|---|---|
| Q1 | "Clean-room" vs TJ's own Eta_Scripts/nMap code | "Q1. I feel like this should spawn out into its own project a clean room rig and agents, skills, etc. But for now, let's implement this as you've specced. I will research and plan externally and come back to the auditor or the advisor with a fully fledged plan on a long-term clean room rig. There is some ownership by the university, my advisor and co-authors. They are copyrighted in the code, and that is why I'd like to build this clean room approach" | Option D as the operator specced it: a **separate** small rig, with no memory shared with eta, reads Eta_Scripts/nMap and writes a behaviour-only spec (inputs, outputs, conventions, edge cases, worked test vectors; no code, no structure-mirroring pseudocode, no copied internal names). A checker seat reviews it. The operator copies only the approved documents into `<planning>` and logs what crossed. **No eta seat ever opens, clones, fetches or searches Eta_Scripts/nMap, or asks the clean-room seats about code.** v0.4.0 does not wait for that spec: TJ's M1 spec pins the conventions (§5.1 D0). |
| Q2 | PD-008: the zip adds enumeration, constrained-core pre-relaxation and Rh(I) (5+2) complexes | "Q2. (b)" (after his first text, "C - Our group enumeration, core frozen pre relaxation, and the rhodium 5 plus 2 test complexes should be a future version as in v1.x", was clarified by the operator) | Core-frozen pre-relaxation **stays in v0.4.0**. R-group/ligand enumeration and the Rh(I) (5+2) complexes move to **v1.x**. The plan lists enumeration at v0.7.0 (PR #14); TJ's word moves it, recorded as a forward note in PD-008 for the lead (§3). |
| Q3 | The v0.4.0 human fixture | "Q3. B" | TJ's M1 only: graft cyclobutene onto TS1a_n to make a TS1b_n guess, gated on the forming-core RMSD to Liu's TS1b_n, with candidates committed for TJ's review. The barrier stays v0.5.0. M1 includes the core-frozen pre-relaxation (Q2 (b)) (§5.8). |
| Q4 | The graft input format | "Q4. A" | TJ's M1 convention: template keep/delete; alignment as ordered `[template, incoming]` pairs; unaligned incoming atoms appended in their own order. `AtomMappingSpec` covers the template side unchanged. Provisional until the YAML/JSON format is defined (TJ Q-E3) (§5.4.1). |
| Q5 | Charge and spin of the product | "Q5. A" | Explicit product charge and multiplicity; electron parity checked; template, fragment and product charges recorded; the sum rule reported, never used to infer (§5.4.2, US-005). |
| Q6 | Numeric bounds | "Q6. A" | M1 forming-core RMSD to Liu's TS1b_n ≤ 0.10 Å. Graft regression against TJ's promoted file 1e-10 Å. Pre-relaxed graft regression \|ΔE\| ≤ 1e-5 Eh and heavy-atom RMSD ≤ 0.01 Å (§5.7). |

### Standing TJ decisions that apply (verbatim)

- LICENCE (11-22 14:57Z): "I would prefer to keep ASE out as it would be a major core dependency. The core work this repo does needs to be purely MIT/BSD/equivalent. The engines for DFT, MLIP, conf search can be copy left. Because they can be replaced with a new engine later. But the core remains." (14:59Z) "It's fine that the engine MACE pulls in ASE just not the core." P1 (11-23): "As long as the license does not taint the license of the entire repo."
- Q1 "A" (the `PRDs/` plan is authoritative; zip copies are reference only). Q2 "B" (the starter is reference only, with a per-version `DISCREPANCIES.md`). Q3 amended: "Build, install, and run these autonomously as to move on to the next step/question."
- v0.3.0 precedents: R1 "R1. A" (candidate outputs committed on the branch; only TJ promotes them at the Phase 3 gate). Q5-style numeric bounds are TJ's to set. Q-E1 "Q1. A" (T3 → v0.5.0, T4 → v0.6.0, T5 → v0.9.0). Q-E3 "Q3. B, but these may need updating as we define the YAML/JSON format." Q-E4 "Q4. A but the files attached can be used as reference." (index fix 1, forming carbons `[1, 2, 3, 5]`, approved).
- The author is "Thomas J. L. Mustard Ph.D."; never push; `PRDs/` stays untouched.

---

## 1. Introduction & Goals

**Problem.** The plan's central idea (Hypothesis 1) is that the bond-forming and bond-breaking core of a transition state barely moves when substituents, ligands or catalysts change. So a known TS can be turned into a good starting guess for a new one by aligning a new fragment onto the conserved core and swapping atoms. v0.3.0 can optimise minima and compute free energies, but nothing in the repo can build such a mapped structure. v0.5.0 (P-RFO TS search, Human Fixture 3 "with mapped substituent") needs exactly that input.

**Solution overview.** A new `eta_rxncat.mapping` package (clean-room, MIT, numpy only):
1. **Alignment:** quaternion superposition (the plan's "quaternion Kabsch"): proper rotation by construction, weighted or unweighted, on ordered atom pairs.
2. **Atom surgery:** ordered `keep`/`delete` on the template, ordered alignment pairs between template and incoming fragment, deterministic output atom order.
3. **Single-substituent grafting:** one incoming fragment per call, with explicit, validated charge and multiplicity of the product, active-atom and constrained-core indices carried through, and a clash check.
4. **Constrained-core pre-relaxation (TJ Q2 (b)):** the grafted structure relaxed with the core atoms frozen, through v0.3.0's `Optimizer` (`frozen_atom_indices`), on either recipe engine.
5. **Fixture (TJ Q3 "B"):** TJ's M1 mapping, which grafts cyclobutene onto the endo TS1a_n (Liu et al. JACS 2013) to give a TS1b_n guess, compared with Liu's own TS1b_n.

**Audience.** TJ, as user and reviewer of the mapped geometries. The build seats. v0.5.0 (which seeds P-RFO from the mapped TS) and v0.7.0 (which enumerates libraries by repeated single grafts).

**Goals (measurable).**
- G1: For a template, a fragment and a valid graft spec, `graft()` returns a `MolecularState` whose atom order is exactly "template keep in keep order, then the unaligned fragment atoms in ascending fragment order", whose kept-template coordinates are bitwise the template's, and whose charge and multiplicity are the explicitly given ones.
- G2: Alignment returns a proper rotation (det = +1) and the optimal RMSD, matching the repo's SVD Kabsch to 1e-10 Å on random inputs.
- G3: On M1, the unrelaxed graft's forming-core RMSD to Liu's TS1b_n is ≤ 0.10 Å (TJ Q6 "A"; measured 0.0498 Å for `[1, 2, 3, 5]`).
- G4: The constrained-core relaxation keeps the frozen core within 1e-8 Å and converges on both recipes.
- G5: `eta_rxncat.mapping` imports no engine, optimizer, RDKit or torch at module import; core stays data-only.

## 2. Confidence Mandate

**Score: 9/10.** TJ settled all six questions. The one point a run must settle is H-M2 (the 23-vs-21 perceived bonds and the uniqueness of the graft → TS1b_n atom map), which is a stop-and-report step in slice 06, not a question.

**Host facts measured for this draft (2026-11-23, scratch under `TMPDIR`, nothing in the repo):**
- M1 pure graft with TJ's lists: alignment RMSD 0.1157 Å over the 4 pairs; the product has 21 atoms with TS1b_n's formula; minimum interatomic distance 1.078 Å; forming-core `[1, 2, 3, 5]` RMSD to Liu's TS1b_n 0.0498 Å; active core `[0..5]` 0.0422 Å; full structure 0.5966 Å (best of 32 graph-isomorphic atom maps).
- RDKit `DetermineConnectivity` perceives 23 bonds in the graft and 21 in TS1b_n. Not yet explained; it is H-M2 (§5.9).
- The starter's own graft test contradicts its own validator: the substituent's `alignment_atoms` `[0, 1, 2]` are all in its `delete_atoms`, which its `AtomMappingSpec` forbids (DV-03).

**Clarifying questions for TJ:** none. If the clean-room nMap spec (Q1) arrives during the build and contradicts a convention here, that is a replan through resolve, never a silent change.

## 3. Scope

### In scope
1. **Starter unpack (first slice):** `PRDs/Eta-RxnCat-v0.4.0.zip` into `docs/prd/v0.4.0/` (ADR-0007), `docs/prd/v0.4.0/DISCREPANCIES.md` with at least §5.10, PD-008 set to `decided (TJ v0.4.0 Q2: "(b)", row <queue-item>: pre-relaxation in v0.4.0; enumeration and Rh(I) (5+2) in v1.x)`, and the v0.4.0 zip hash in `PLAN_DISCREPANCIES.md` corrected (it lists `ad092dff…`, the zip is `6214b5e1…`).
2. **Core contracts:** `GraftSpec` and `GraftResult` in `eta_rxncat.core` (§5.4). `AtomMappingSpec` (ADR-0005) is reused unchanged for the template side.
3. **`eta_rxncat.mapping.align`:** quaternion superposition and RMSD.
4. **`eta_rxncat.mapping.graft`:** atom surgery and single-substituent grafting with charge/spin, active atoms, constrained core and a clash check.
5. **`eta_rxncat.mapping.relax`** (TJ Q2 (b)): constrained-core pre-relaxation through the `Optimizer` interface.
6. **Fixture M1** (TJ Q3 "B"): TJ's three XYZ files, the provisional mapping file, tier-D tests, and the candidate outputs (the graft, and the relaxed graft per recipe).
7. **Acceptance record and Phase 3 gate**, as in v0.3.0 (ADR-0027).
8. **Docs:** README Features and Roadmap from the record, CHANGELOG `[Unreleased]` (scribe).

### Out of scope
- R-group/ligand **library enumeration** and multi-site grafting in one call: moved to v1.x by TJ Q2 (b) (the plan lists it at v0.7.0, PR #14; the lead reconciles the roadmap). A double graft is two single grafts.
- **TS optimisation, P-RFO, the barrier and the active-core mode filter:** v0.5.0. Tier 3 as a test of ΔG‡ stays v0.5.0 (TJ Q-E1 "A"); v0.4.0 uses only M1's mapping half.
- **Rh(I) (5+2) reference complexes** (the zip's done criterion): v1.x (TJ Q2 (b)).
- **Store caching** of grafts and relaxations: the graft is a cheap pure function, and the relaxation is a test-time call. Caching mapped stages belongs to the runner (v0.5.0/v0.8.0).
- **ReactionGraph execution** and YAML graph loading of TJ's 5-tier files (v0.8.0/v0.9.0). The M1 mapping file is provisional (TJ Q-E3).
- **The covalent topology audit** (v0.9.0). v0.4.0 reports perceived bonds and does not gate on them.
- **Automatic atom-map or core detection** (MCS). The caller gives every index.
- **GUI keep/delete selection** (v1.1.0+).
- Any change to `thermo/`, `conformers/`, `engines/` or `store/`.

## 4. User Stories (Atomic)

| ID | User Story | Acceptance Criteria | Priority |
|---|---|---|---|
| US-001 | As the builder, I want the v0.4.0 starter unpacked as reference with its discrepancies listed, so that later questions trace to a row. | `docs/prd/v0.4.0/` holds the 32 zip files byte-identical (sha256 list in the slice); no gate scans it (ADR-0007). `DISCREPANCIES.md` lists at least §5.10. PD-008 reads `decided` with TJ's Q2 answer and row. The `PLAN_DISCREPANCIES.md` hash cell for the v0.4.0 zip equals the measured `6214b5e1…`, with a note. | P0 |
| US-002 | As a library user, I want strict frozen contracts for a graft request and its result, so that a graft is validated before any geometry is touched. | `GraftSpec`, `GraftResult` per §5.4, `CoreModel`, ADR-0003 strict. Each validator has a passing and a rejecting test. `import eta_rxncat.core` still loads no numpy or RDKit. | P0 |
| US-003 | As a chemist, I want quaternion superposition of ordered atom pairs, so that alignment is exact, reflection-free and fast. | `mapping.align.superpose(mobile, reference, weights=None)` per §5.5.1. Tests: a known rotation + translation is recovered to 1e-10 Å; det(R) = +1 on random inputs including a mirror image (which gives a non-zero RMSD, never a reflection); RMSD equals `thermo._geometry.kabsch_rmsd` within 1e-10 Å on 1000 random sets; fewer than 3 pairs, or 3 collinear points, raise `AlignmentError`. | P0 |
| US-004 | As a chemist, I want ordered keep/delete/alignment atom surgery, so that the mapped structure's atom order is predictable and downstream indices stay valid. | `mapping.graft.graft(template, fragment, spec)` per §5.5.2. The product order is the template keep list, then the unaligned fragment atoms ascending. Kept template coordinates are bitwise unchanged. `GraftResult.index_map` gives every product atom's source (`template`, i) or (`fragment`, j). Tests on a hand-built CH3Cl → CH3F graft and on M1. | P0 |
| US-005 | As a chemist, I want charge and multiplicity of the product explicit and checked, so that a graft never silently produces an impossible electronic state (TJ Q5 "A"). | The product takes `spec.product_charge` and `spec.product_multiplicity`. Electron parity is checked by `MolecularState`. `GraftResult` records the template, fragment and product charges and `charge_sum_rule_holds_bool` (product = template + fragment). It is reported, never used to infer. | P0 |
| US-006 | As a chemist, I want active atoms and the constrained core carried through the graft, so that v0.5.0's mode filter and the pre-relaxation see the right atoms. | Template `active_atom_indices` and `spec.constrained_core` are re-indexed through `index_map`. An active or core atom in `delete` raises `GraftInputError`. A clash (any product pair closer than `min_distance_angstrom`, default 0.5 Å, keyed) raises `GraftClashError` naming the pair. | P0 |
| US-007 | As a chemist, I want the graft pre-relaxed with its conserved core frozen, so that the substituent region is reasonable before TS search (TJ Q2 (b)). | `mapping.relax.relax_constrained_core(state, engine, optimizer, core_indices)` per §5.5.4 calls `Optimizer.minimize(..., frozen_atom_indices=core)`. The core moves ≤ 1e-8 Å. Engine and optimizer errors propagate unchanged. Tests: a fake engine (tier D), then UFF with `opt_geometric`. | P0 |
| US-008 | As TJ, I want my M1 mapping run end to end, so that I can review the mapped TS1b_n guess against Liu's TS1b_n (TJ Q3 "B"). | §5.8. Tier D: the graft's formula and atom count equal TS1b_n's; the forming-core `[1, 2, 3, 5]` RMSD (fix 1, TJ Q-E4 "A") to Liu's TS1b_n ≤ 0.10 Å (TJ Q6 "A"); the active-core and full RMSDs are reported. Candidates: `m1_graft.json` and `m1_relaxed.<recipe>.json` (xtb, uma), committed on the branch (TJ R1 "A"). | P0 |
| US-009 | As TJ, I want an acceptance record and a split verdict, so that v0.4.0's claims come from a record and cannot pass on a pending check. | `docs/prd/v0.4.0/ACCEPTANCE_RESULT.json` (as v0.3.0, ADR-0027): per check the real outcome (`pass`/`fail`/`pending_promotion`/`skipped` with reason); the verdict is `pass` only with zero `fail`, `pending_*` or missing checks (R56). | P0 |

## 5. Technical Specifications

### 5.1 Architecture and trade-offs

```
mapping/relax.py ─► optimize/ (Optimizer interface, v0.3.0) ─► engines/ (unchanged)
      │
mapping/graft.py ─► mapping/align.py (numpy only)
      │
      └────────► core/ (GraftSpec, GraftResult, MolecularState, AtomMappingSpec)
```

**Decisions (architect; the red team may challenge each):**
- **D0: clean-room source (TJ Q1).** The code is written from the plan, the 2015 paper's published description, TJ's 5-tier M1 spec and this draft. TJ's reason: nMap's code is partly owned by "the university, my advisor and co-authors". No eta seat opens, clones, fetches or searches Eta_Scripts/nMap. The only nMap-derived input allowed is an approved behaviour-only spec from the separate clean-room rig, placed by the operator in `<planning>`. It is optional for v0.4.0.
- **D1: quaternion superposition in `mapping/align.py`; `thermo/_geometry.py` is not touched.** The plan says "quaternion Kabsch". Horn's quaternion method gives a proper rotation by construction, from the top eigenvector of a 4×4 symmetric matrix (`numpy.linalg.eigh`), with no reflection fix-up. The SVD Kabsch in thermo stays as the independent cross-check in tests (US-003). Merging the two is not worth touching thermo (§6).
- **D2: the template side reuses `AtomMappingSpec` (ADR-0005) unchanged.** Its rules already fit M1: keep and delete partition the template, alignment ⊆ keep with ≥ 3, anchors ⊆ keep. The fragment side is a new ordered list `fragment_alignment`, paired by position with the template's `alignment`. This is TJ's `[[template, incoming], …]` pair list, split into two ordered lists. ADR-0005 needs no amendment.
- **D3: the fragment's kept atoms are its unaligned atoms (TJ's M1 convention, TJ Q4 "A").** Aligned fragment atoms are dropped, because their template partners take their place. There is no fragment `delete` list in v0.4.0. M1 needs none (10 − 4 = 6 appended, 15 + 6 = 21 = TS1b_n). A fragment with leaving atoms is a v0.7.0 question.
- **D4: kept template atoms are never moved.** The fragment moves onto the template; the template frame is the product frame. So the conserved core is exact by construction before relaxation.
- **D5: explicit charge and multiplicity (TJ Q5 "A").** As AGENTS.md "Scientific standards" and the plan's "per-step mandatory `(charge, multiplicity)`" require. The sum rule is reported.
- **D6: the constrained core is frozen, not restrained (TJ Q2 (b)).** It reuses `frozen_atom_indices` (geomeTRIC `$freeze`, v0.3.0). TJ's 5-tier text "held within 0.15 Å RMSD" is met trivially. A harmonic restraint would need a new optimizer feature.
- **D7: no store caching in v0.4.0** (§3).

**Rejected:** porting the starter's `graft_substituent_onto_template` (it does not run against its own validator, and it adds `charge_delta` inference); a second `AtomMappingSpec` on the fragment (a fragment's aligned atoms are dropped, which ADR-0005's alignment ⊆ keep forbids); MCS-based automatic mapping (out of scope).

### 5.2 Blast radius

Measured: `python3 .agents/scripts/hyper_ledger.py impact --files src/eta_rxncat/mapping/__init__.py,src/eta_rxncat/core/models.py,src/eta_rxncat/core/graph.py` gives:
- `nodes: [eta_rxncat_core, eta_rxncat_scaffold]`;
- `blast_radius: [eta_rxncat_cli, eta_rxncat_conformers, eta_rxncat_core, eta_rxncat_engines, eta_rxncat_optimize, eta_rxncat_scaffold, eta_rxncat_species_runner, eta_rxncat_store, eta_rxncat_thermo]`;
- `unmapped: []`.

The blast radius is wide because core is upstream of everything. The new code adds to core and touches nothing downstream.

**Ledger changes (by `hyper_ledger.py`/`hypergraph_updater.py` only; `--id` on existing nodes):**
- New node `eta_rxncat_mapping`: `src/eta_rxncat/mapping/**`, `tests/unit/mapping/**`.
- `eta_rxncat_scaffold` loses `src/eta_rxncat/mapping/**` (its description is at 1975/2000 characters: do not grow it).
- `eta_rxncat_core` gains no globs (`core/**`, `tests/data/**` cover it).
- Fixture inputs under `tests/data/human_fixtures/e2e5/**` are covered by `eta_rxncat_core` (`tests/data/**`) and `eta_rxncat_species_runner` (`tests/data/human_fixtures/**`). The M1 tests live in `tests/unit/mapping/` and `tests/e2e/` (species_runner), so no new glob is needed there.

### 5.3 Execution checklist (proposed slices; resolve compiles the final list)

1. **01-starter:** US-001.
2. **02-graft-contracts:** US-002.
3. **03-align:** US-003.
4. **04-graft:** US-004, US-005, US-006.
5. **05-constrained-relax** (TJ Q2 (b)): US-007.
6. **06-m1-fixture** (TJ Q3 "B"): US-008. It writes and commits candidates (TJ R1 "A").
7. **07-acceptance-record:** US-009, the record with real outcomes.
8. **PHASE 3 GATE:** TJ reviews the committed candidates and promotes the ones he accepts. Only TJ writes `tests/fixtures/v0.4.0/`.
9. **08-acceptance-verdict:** after promotion, the verdict run with `ETA_RXNCAT_ACCEPTANCE=1`.

Order: 01 → 02 → 03 → 04 → 05 → 06 → 07 → gate → 08. One slice at a time (the ledger takes no parallel writes).

### 5.4 Contracts (core, `extra="forbid"`, frozen, ADR-0003 strict; units in names)

**5.4.1 `GraftSpec` (core/mapping_models.py)**
- `template: AtomMappingSpec`, over the template's index space. `alignment` is the ordered template side of the pairs.
- `fragment_alignment: list[StrictInt]`: the ordered fragment side, the same length as `template.alignment`, unique, ≥ 0.
- `constrained_core: list[StrictInt]`: template indices, ⊆ `template.keep`, unique (may be empty).
- `product_charge: StrictInt`, `product_multiplicity: PositiveInt` (TJ Q5 "A").
- `min_distance_angstrom: PositiveFiniteFloat = 0.5`.
- Validators: the lengths match; core ⊆ keep. The ranges against real atom counts are checked by `graft()` (`AtomMappingSpec.check_atom_count`, and fragment indices < fragment atom count).

**5.4.2 `GraftResult` (core)**
- `product: MolecularState`.
- `index_map: list[tuple[Literal["template","fragment"], NonNegativeInt]]` (one per product atom, in product order).
- `alignment_rmsd_angstrom: NonNegativeFiniteFloat`.
- `template_charge`, `fragment_charge`, `product_charge`: `StrictInt`; `charge_sum_rule_holds_bool: bool`.
- `constrained_core_product_indices: list[NonNegativeInt]`, `active_product_indices: list[NonNegativeInt]`.
- `min_interatomic_distance_angstrom: PositiveFiniteFloat`.
- Validator: `len(index_map) == product atom count`.

**5.4.3 Errors (`mapping/errors.py`):** `MappingError` with `AlignmentError` (fewer than 3 pairs, degenerate or collinear points, shape mismatch), `GraftInputError` (index out of range, active/core atom deleted, fragment alignment invalid), and `GraftClashError` (pair, distance). No function returns its input or a partial result in place of an error.

### 5.5 Algorithms (normative where a test depends on them)

**5.5.1 Superposition (`mapping/align.py`).**
- Centre both point sets (weighted centroids if `weights` is given, positive and finite).
- Build the 4×4 symmetric key matrix from the 3×3 correlation matrix (Horn 1987). The rotation is the unit quaternion of its largest eigenvalue.
- RMSD comes from the residual coordinates, not from the eigenvalue formula, to avoid round-off.
- Degenerate: if the two largest eigenvalues coincide within 1e-12 relative (collinear or < 3 independent points), raise `AlignmentError`.
- Returns `(rotation 3×3, translation 3, rmsd_angstrom)`; `apply(coords)` transforms any coordinates.

**5.5.2 Graft (`mapping/graft.py`).**
1. Check `spec.template` against the template atom count, and `fragment_alignment` against the fragment's.
2. Superpose `fragment[fragment_alignment]` onto `template[template.alignment]` (§5.5.1, unweighted).
3. Product atoms: `template.keep` in keep order (coordinates copied, never recomputed), then fragment atoms not in `fragment_alignment`, in ascending fragment index, transformed.
4. Re-index active atoms and the constrained core. Deleting either is `GraftInputError`.
5. Clash check over all product pairs.
6. Build `MolecularState` with the explicit charge and multiplicity (parity checked there). `metadata` gets `alignment_rmsd_angstrom` and the source names.

**5.5.3 Reporting helpers.** `core_rmsd_angstrom(a, b, indices_a, indices_b)` superposes and reports the RMSD over the listed atoms (used by the fixture). Perceived bond counts use RDKit `rdDetermineBonds.DetermineConnectivity`, imported lazily inside the helper; they are reported only.

**5.5.4 Constrained-core relaxation (`mapping/relax.py`, TJ Q2 (b)).** `relax_constrained_core(state, engine, optimizer, core_indices, options=None) -> OptimizationResult` calls `optimizer.minimize(state, engine, frozen_atom_indices=core_indices, options=...)`, then asserts that the core moved ≤ 1e-8 Å. It never catches `EngineError`/`OptimizerError`. A ground-state optimizer on a TS guess is a pre-relaxation only. The result is **not** a minimum and is never run through `check_ground_state`.

### 5.6 Dependencies and licence

No new dependency. `mapping/align.py` and `graft.py` use numpy (base). RDKit (base) is used lazily in the reporting helper. `relax.py` uses the `Optimizer` interface; geomeTRIC stays in the `opt-geometric` extra (ADR-0023). `tests/unit/test_package.py` gains: `import eta_rxncat.mapping` loads no `geometric`, `torch`, `pyscf`, `fairchem` or `rdkit`. Licence gate profiles are unchanged.

### 5.7 Test tiers and tolerances (TJ Q6 "A")

- **Tier D (deterministic, `.venv`, offline):** alignment (1e-10 Å), surgery and order (exact), index maps (exact), charge bookkeeping (exact), clash (exact), M1 graft formula and core RMSD ≤ 0.10 Å (TJ Q6 "A"; the plan's Hypothesis 1; measured 0.0498 Å).
- **Tier N (candidate → TJ review → promotion):** `m1_graft.json` (deterministic, regression 1e-10 Å once promoted) and `m1_relaxed.<recipe>.json` (regression |ΔE| ≤ 1e-5 Eh and heavy-atom RMSD ≤ 0.01 Å, TJ Q6 "A").
- **v0.3.0 lessons designed in:** numeric derived keys carry unit suffixes (R54); no order-dependent lists in compared outputs (R55: compare `index_map` as a whole, and sorted values); tests record their real outcome (R56); no seat reads candidates, including through `git show` (ADR-0027).

### 5.8 Fixture M1 (TJ Q3 "B"; provisional per TJ Q-E3 and Q4 "A")

- Files (TJ's, byte-identical, sha256 measured from the 5-tier builder run in scratch):
  - `tests/data/human_fixtures/e2e5/xyz/TS1a_n.xyz` `c43753744532f36b0a3ac77b6797e7442a9dd0ee246c84edf76a34ea5810f267`;
  - `…/6_cyclobutene.xyz` `8b25312f3c3b4948c4d3d4de6cdd2396516147dc5fc52ed2d94f7a259ab4e990`;
  - `…/TS1b_n.xyz` `677d570d68f4d51cdf2efb29474cb26751e617b811350f77bf532d4d6785a457` (Liu & Houk JACS 2013 SI S8);
  - `SOURCES.md` gains these three rows (citation, DOI 10.1021/ja408437u, SI page, transcriber "TJ", sha256).
- `tests/data/human_fixtures/e2e5/m1_ts1a_n_to_ts1b_n.yaml` (team-drafted, provisional), with TJ's lists verbatim: keep `[0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15]`, delete `[7, 16, 17]`, alignment `[[2, 0], [3, 3], [10, 4], [11, 9]]`, active `[0, 1, 2, 3, 4, 5]`. The constrained core is `[1, 2, 3, 5]`, fix 1 approved by TJ Q-E4 "A" in place of the spec's `[0, 2, 3, 4]`, with that note. Product charge 0, multiplicity 1.
- **Graft → TS1b_n atom map:** TS1b_n's numbering is not "keep + appended" (its C7 and C8 are the new CH2 carbons). The team derives the map once, by graph isomorphism over the perceived connectivity, writes it into the YAML, and a tier-D test re-derives it and asserts equality (the v0.3.0 SMILES pattern). If the derivation is ambiguous beyond symmetry-equivalent H, stop and report (H-M2).
- Checks: see US-008. The relaxation runs on `xtb_subprocess`/gfn2 and `uma_direct`/uma-s-1p2p1 with `GeometricOptimizer`, core frozen. Its full RMSD to TS1b_n is reported, not gated.

### 5.9 Host facts and stop-and-report steps

| # | Fact | How | Status |
|---|---|---|---|
| H-M1 | M1 pure-graft numbers (§2) | scratch script on the builder's XYZ | measured 2026-11-23 |
| H-M2 | Why the graft perceives 23 bonds against TS1b_n's 21, and whether the graft → TS1b_n atom map is unique up to symmetry-equivalent H | RDKit in slice 06 | open |
| H-M3 | `Optimizer.minimize` with `frozen_atom_indices` holds atoms to ≤ 1e-8 Å on xtb and UMA | slice 05 run | v0.3.0 tested UFF only |
| H-M4 | `numpy.linalg.eigh` determinism for the 4×4 key matrix across runs on this host | slice 03 | to verify |

### 5.10 Starter discrepancies (minimum set for `docs/prd/v0.4.0/DISCREPANCIES.md`)

| ID | Starter | Behaviour | v0.4.0 decision |
|---|---|---|---|
| DV-01 | plan in zip, PR #9 | adds enumeration, constrained-core pre-relaxation, "<0.1 Å core RMSD on Rh(I) (5+2)" | TJ Q2 (b): pre-relaxation in v0.4.0; enumeration and Rh(I) in v1.x (PD-008 decided) |
| DV-02 | `mapping/core_mapper.py` `kabsch_align` | SVD with determinant fix | quaternion (D1) |
| DV-03 | `tests/unit/test_v040_core_mapper.py` | substituent alignment atoms are all deleted, which its own `AtomMappingSpec` validator rejects | fragment alignment is its own list (D2, D3) |
| DV-04 | `core/models.py` `AtomMappingSpec` | fields `keep_atoms`, `delete_atoms`, `alignment_atoms`, `attachment_anchors`; keep ∪ delete need not cover all atoms | the v0.1.0 contract (`keep`, `delete`, `alignment`, `anchors`, partition) is kept (ADR-0005) |
| DV-05 | `graft_substituent_onto_template` | `charge = template.charge + charge_delta`; multiplicity copied from the template | explicit product charge and multiplicity (D5) |
| DV-06 | same | `keep_atoms` minus `delete_atoms` silently skipped | the partition is validated; an error, never a skip |
| DV-07 | same | `metadata["core_alignment_rmsd"]` rounded to 6 d.p. | unrounded `alignment_rmsd_angstrom` in `GraftResult` |
| DV-08 | same | `name` field on `MolecularState` | not in the v0.1.0 contract; names go in metadata |
| DV-09 | `tests/e2e/fixtures/example_reaction_graph.yaml` | a mapping with keep `[0,1,2]`, delete `[3]`, `attachment_anchors` | reference only; the YAML/JSON format is undefined (TJ Q-E3) |
| DV-10 | `PLAN_DISCREPANCIES.md` | lists the v0.4.0 zip as `ad092dff…` | measured `6214b5e1…`; corrected with a note |

### 5.11 Files touched (per proposed slice)

- **01:** `docs/prd/v0.4.0/**` (new), `docs/prd/PLAN_DISCREPANCIES.md`.
- **02:** `src/eta_rxncat/core/mapping_models.py` (new), `src/eta_rxncat/core/__init__.py`, `tests/unit/core/test_core_mapping_models.py` (new), `tests/unit/test_package.py`.
- **03:** `src/eta_rxncat/mapping/{__init__,align,errors}.py`, `tests/unit/mapping/test_align.py`.
- **04:** `src/eta_rxncat/mapping/{graft,report}.py`, `tests/unit/mapping/test_graft.py`.
- **05:** `src/eta_rxncat/mapping/relax.py`, `tests/unit/mapping/test_relax.py`.
- **06:** `tests/data/human_fixtures/e2e5/{xyz/TS1a_n.xyz,xyz/6_cyclobutene.xyz,xyz/TS1b_n.xyz,m1_ts1a_n_to_ts1b_n.yaml,SOURCES.md}`, `tests/unit/mapping/test_m1_fixture.py`, `tests/e2e/test_m1_relax.py`; commits `tests/candidate_outputs/v0.4.0/*` (never read).
- **07/08:** `tests/acceptance/test_accept_v040.py`, `docs/prd/v0.4.0/ACCEPTANCE_RESULT.json`, README (derived), CHANGELOG (scribe).

## 6. Negative Constraints

- **DO NOT** open, clone, fetch or search Eta_Scripts/nMap (GitHub or any local copy), or ask the clean-room rig's seats about its code (TJ Q1). Never copy code from the starter either.
- **DO NOT** treat a clean-room nMap spec as binding without resolve: a conflict with this draft is a replan.
- **DO NOT** move, round or recompute kept template coordinates during a graft.
- **DO NOT** infer a product charge or multiplicity, or copy the template's, without the explicit spec values.
- **DO NOT** allow a reflection in any alignment.
- **DO NOT** implement enumeration, multi-site grafting, TS optimisation, MCS mapping or YAML graph loading in v0.4.0.
- **DO NOT** change `thermo/`, `conformers/`, `engines/`, `store/`, `optimize/` or ADR-0005's `AtomMappingSpec`. Stop and report if a slice needs to.
- **DO NOT** run `check_ground_state` on a pre-relaxed TS guess, or call it a minimum.
- **DO NOT** write `tests/fixtures/`, promote a candidate, or read `tests/candidate_outputs/` or `spec/archive/` (including through `git show`).
- **DO NOT** edit TJ's XYZ files; they land byte-identical. Never run TJ's builder script inside the repo.
- **DO NOT** loosen a TJ bound to make a run pass; a miss is a stop-and-report.
- **DO NOT** edit `architecture.yml` by hand, run `HACF-install.sh`/`HACF-uninstall.sh`/`hyper_migrate.py apply`, push, tag, or modify `PRDs/`.

## 7. Risks & Mitigation

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The graft → TS1b_n atom map is ambiguous (H-M2), so the core RMSD is ill-defined | Low (the core carbons are distinct by connectivity) | Medium | Derive once, write into the fixture, re-derive in a test; stop and report if ambiguous. |
| Freezing 4 core atoms lets the rest of a TS guess drift toward a minimum during pre-relaxation | Medium | Medium for v0.5.0 | Reported full RMSD to TS1b_n; `maxiter` keyed; v0.5.0 decides the right freeze set from data. |
| A clash threshold of 0.5 Å misses near-clashes | Medium | Low | Keyed; the minimum distance is always reported. |
| The clean-room nMap spec arrives mid-build and disagrees with M1's conventions | Medium | Medium (replan) | TJ's M1 spec governs v0.4.0; a conflict goes to resolve as a replan with both documents cited. |
| A seat touches nMap code (search, fetch, a cached clone) | Low | High (TJ's copyright concern) | Hard rule in §6 and in every brief; the operator logs everything that crosses. |
| The starter's broken test misleads the builder | Medium | Low | DV-03; the starter is reference only. |

## 8. Success Metrics

- Every user story passes. Every AGENTS.md required check exits 0 in each slice.
- Alignment matches SVD Kabsch within 1e-10 Å on 1000 random sets, with det(R) = +1 every time.
- M1: forming-core RMSD ≤ 0.10 Å (TJ Q6 "A"), recorded in `ACCEPTANCE_RESULT.json` with the commit sha.
- Candidates committed (TJ R1 "A"); `tests/fixtures/v0.4.0/` written only by TJ; the verdict is `pass` with zero `fail`, `pending_*` or missing checks.
- `import eta_rxncat.mapping` loads no heavy module (test).
- `docs/prd/v0.4.0/DISCREPANCIES.md` has at least 10 rows; PD-008 is decided.
