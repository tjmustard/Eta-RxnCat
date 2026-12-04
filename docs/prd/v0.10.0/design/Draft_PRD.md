---
intent: 'eta v0.10.0: openconf (MIT, pinned 0.0.21, Python 3.12+) joins eta''s default conformer search (minima: two-pass ETKDG plus openconf; TS ensembles: openconf frozen-pose search); frozen atoms become a project concept (TS active atoms plus atoms that control selectivity or product outcome); metal minima become plannable through graph-identity species; Tiers 1–5 rerun on the new default, with a reported proline_N check and openconf''s own Cu TS as a transition-metal reproducibility example, a tutorial and Phase 3 deltas for TJ.'
hacf_schema: 1
hacf_type: SuperPRD
hacf_status: draft
lore_refs: [ADR-0001, ADR-0010, ADR-0013, ADR-0014, ADR-0016, ADR-0019, ADR-0025, ADR-0026, ADR-0027, ADR-0035, ADR-0036, ADR-0041, ADR-0042, ADR-0043, ADR-0044, ADR-0047, ADR-0049, ADR-0050]
---

# SuperPRD: eta v0.10.0 — openconf in the Default Conformer Search, Frozen Atoms, Metal Species

**Draft rev 1, architect, 2026-12-03.** Row `<queue-item>` (lead). TJ's answers are in `<queue-item>`.
The red team's rev 0 report is `RedTeam_Report.md`, sha256 `a8c10459…4992` (0C/6H/8M/7L, plus M-9 in its
status table).

**This file supersedes `Draft_PRD.md` (rev 0, sha256 `fed866d1…ea4ea`) in full.** Rev 0 was handed off, so
it is left unedited. Licence and API evidence is unchanged (`licence-verification.md`; L-1/L-2 corrections
are in §0). The conflicts note is `CONFLICTS_rev1.md` (it supersedes `CONFLICTS.md`).

- **Base:** v0.9.0 release, origin/main `2f7b09c`. Code facts come from `git show 2f7b09c:<path>`.
- **Version:** 0.9.0 → 0.10.0. v0.10.1 stays paused and is rebased after v0.10.0 (§9.4).
- **Lore:** 49 CANON (binding), 24 PROPOSED (context only).
  - **ADR-0025** (two-pass ETKDG, the s-cis class) **stays intact**: the minima default is a union pool
    (R5, H-4).
  - **ADR-0043** (ETKDG TS sampler) is amended: openconf becomes the TS default.
  - **ADR-0041**'s "omit at default" exception is **explicitly widened** to the sampler keys, to keep
    `plan_sha256` stable (H-1).
  - **ADR-0035/0047:** `active_atom_indices` keeps its gate meaning (R3).
  - **ADR-0050:** openconf sampler faults join its allow-list (R10).

## 0. Changes from rev 0 (for the red team's delta pass)

### 0.1 From TJ's answers (row `<queue-item>`)

| # | Rev 0 | Rev 1 | Driver |
|---|---|---|---|
| T1 | openconf opt-in; byte-equal everywhere | openconf is in the **default** search for minima (as a union, see R1 below) and is the default sampler for TS ensembles. ETKDG stays a keyed option. **No automatic fallback.** Results change; Tiers 1–5 rerun; every changed fixture is a Phase 3 delta | Q-O2 B |
| T2 | Q-O1 open | `openconf==0.0.21` core dependency; `requires-python >=3.12,<3.14` | Q-O1 A |
| T3 | TM via a new `conformers search` command | **Command dropped.** TM goes through plans. v0.10.3's GW-1 (graph-identity species) and both large-complex carries move in. GW-2 stays in v0.10.4 (TJ Q-U1 A, 12-01) | Q-O3 B |
| T4 | Martínez 2022 Ru recommended | openconf's own Cu TS (MIT, Rowan/eSEN, no paper): a reproducibility example | Q-O4 B |
| T5 | Frozen set for the sampler only | **Frozen atoms** become a project concept with TJ's definition, used by sampler, pre-relaxation and graft relaxation. New field `selectivity_atoms`; recorded computed set; lore proposal quoting TJ | Q-O5 A + definition |
| T6 | Pinned-bounds carries | The reported proline_N check decides it. CREST is shelved | Q-O6 C |

### 0.2 From the red team (rev 0 report)

| Finding | Rev 1 change |
|---|---|
| **H-1** | Every sampler and openconf key is **omitted from dumps at its default** (wrap serializers, ADR-0041 widened explicitly). Plans without new keys keep `plan_sha256`. A new unit test re-dumps every committed plan and fixture under `tests/fixtures/` and `tests/e2e/data/` and asserts byte equality (R4, R7). The flip still changes run *results*, and those are the Phase 3 deltas (R18). |
| **H-2** | **Flat scalar keys** in `conformer_options`: `sampler`, `openconf_preset`, `openconf_max_out`, `openconf_pool_max`, `openconf_n_steps`, `openconf_energy_window_kcal_mol`. The same keys go in `TSEnsembleOptions`. No nested object. **TS sampling is plan-wide** (`ensemble_options` is one top-level field); `selectivity_atoms` is per template. US-4 corrected. |
| **H-3** | One seed per path, **≥ 1 under openconf** (seed 0 is random in openconf: `random_seed or -1`). The adapter **saves and restores** `random.getstate()` and `np.random.get_state()` in a `finally`. It is documented as not thread-safe: one call at a time per process. Unit tests cover both (R1). |
| **H-4** | The minima default is a **union pool**: eta's unchanged two-pass ETKDG pool (seeds first; ADR-0025 intact), then openconf members (`origin="openconf"`), then eta's pre-dedup. `sampler: openconf` (openconf only) and `sampler: etkdg` are keyed alternatives. A butadiene s-cis unit test is added. TJ is asked to confirm with **Q-N2** (Recommended: union) (R5). |
| **H-5** | The proline_N check counts **openconf-sourced** members only (`source` starting `openconf:`), never the seed. The TS preset default is chosen by PM1 over presets (the red team measured `analogue`/`ensemble` 1 sample, `rapid` 2–4). Per-preset counts are reported (R7, R17). |
| **H-6** | The automorphism cap is owned by slice 03: `ConformerInputError` at the cap and RDKit's silent `maxMatches=1000` truncation are detected and recorded per node (`dedup_capped`), never crashing. For inputs containing a metal, dedup uses automorphisms of the H-suppressed graph. σ at the cap is `1`, flagged `provisional` (R10, R12). PM3 counts automorphisms for the Cu TS. |
| **M-2** | Constraint reworded: "openconf's FF energies select its output; eta never reports, weights or thermo-uses them." `generated_before_truncation` is recorded. For metal inputs `openconf_max_out = openconf_pool_max`, or a "truncated by FF energy" flag (R5, R8). |
| **M-3** | Topology audit for metal inputs is record-only (`topology_policy: report`), with flipped pairs listed per member (R11, R14). |
| **M-4** | `openconf_pool_max` defaults to `max(preset.pool_max, openconf_max_out)`. `max_out > pool_max` is refused at **plan validation** (`openconf_max_out_exceeds_pool`), never at run time. One seed (R1). |
| **M-5** | Metal **TS** nodes are in scope (the Cu TS is one). The openconf molecule for a metal fragment is the seed's perceived connectivity with single bonds and `NoImplicit` (as `_fragment_mol`'s fallback and openconf's `read_xyz` build it), tested at the Cu TS (R7). |
| **M-6** | SR-3 added: `uv run --no-sync` in the main checkout; worktree runs use `PYTHONPATH=<wt>/src`, never `uv` inside a worktree. PMs use a scratch venv from the lock plus `uv pip install openconf==0.0.21`. Every heavy PM has the blocking host check (§5.9). |
| **M-7** | Resolve greps the v0.10.1 branch for `max_research`/`conformer_options` dumps in fixtures. The uv.lock conflict is resolved by re-locking, never by a text merge (§9.4). |
| **M-8** | **6 slices**, one heavy. Heavy commands carry an explicit `openconf_max_out` from PM4/PM5. The tutorial uses GFN2 (§5.8). |
| **M-9** | Cu TS provenance recorded: repo tag v0.0.21, file added in commit `73090f0`, a test fixture not shipped in the wheel. It is eSEN-small-optimised, so eta **re-locates it on UMA and GFN2** (the TS node's own P-RFO + gates) before it is a reference. Forming bonds and frozen atoms are derived from eta's located TS. Resolve reads the OMol25/eSEN model terms for outputs once and records them (PM9; stop-and-report if they restrict reuse) (R14). |
| M-1, M-7 (partly), H-1 (byte-equal goal) | Superseded by TJ's answers. M-1's wording is carried into the v0.10.3 note only. |
| **L-1** | The inventory row records eta's **locked** rdkit **2026.9.2**. |
| **L-2** | The wording is now "CSD-derived torsion statistics as redistributed in RDKit (BSD-3)". A vendoring fallback would carry RDKit's and openconf's notices. |
| **L-3** | PM2 shrinks to the TM case; the organic and proline_N byte equality across numpy forks is already measured by the red team. |
| **L-4** | CHANGELOG "Breaking"; the lock is regenerated in the same commit as `requires-python`. |
| **L-5** | `NoImplicit` is part of the adapter's input contract, with a test; `openconf_atom_order_changed` remains the backstop. |
| **L-6** | Under the union default the stage-key line `species.py:657` (first `etkdg` member) works unchanged. Under `sampler: openconf` the slice names the code change: the key comes from the first openconf member. |
| **L-7** | Exit plan: the exact pin plus the lock hash; an upgrade is its own slice; fallback is vendoring the pure-Python MIT package with notices. |
| **Q-N1** | TJ already chose "CREST shelved" (Q-O6 C, lead summary). Not re-asked. The verdict reports the proline_N per-preset numbers so TJ can reopen it. |

### 0.3 Structure

- 6 slices (rev 0 had 7).
- New TJ questions: **Q-N2** (the red team's; union), **Q-R1** (a real-engine TM minimum) and **Q-R2**
  (behaviour when openconf fails).

### TJ decisions (verbatim; binding)

| Id | Text (verbatim) | Effect |
|---|---|---|
| Ask | "I want to try out this confirmational search, and I want to make sure that it gets into ETA's v0.10.0. … Check its licensing and everything to ensure that it can be used seems to cover both organic and transition metal complexes" | The release |
| Placement | "I'd actually like to delay v0.10.1 and add this to v0.10.0 as its own release. Pause v0.10.1 …" | Own release |
| Q-O1 | "A: Core dep, py≥3.12 (Rec)" | R1 |
| Q-O2 | "B: Default now" | R4–R10, R15–R18 |
| Q-O3 | "B: Pull metal work in" | R11–R12 |
| Q-O4 | "B: openconf's Cu TS" | R14 |
| Q-O5 | "A: Core + face closure", and: "Just because an atom is not part of the transition state bond forming or breaking process. If it controls the facial selectivity, it should be part of the frozen atoms in a transition state search, confirmational search, etc. So we need to define the meaning of frozen atoms to not only include the transition state active atoms, but also atoms that control selectivity or any kind of product outcome" | R2–R3 + lore |
| Q-O6 | "C: Drop if openconf works" | R17 |
| Standing | Core licence MIT/BSD; PRDs read-only; Phase 3 on a page; cite every paper, verified DOIs (ΔG → Grimme 2012); no PDFs; clean room; scrub gate; host-queue heavy rule (UMA `--ram-mb 6144`, GFN2 `4096`, no `--gpu`) | SR-1–SR-3 |

### OPEN TJ questions (new; each with a Recommended option)

| Id | Gap | Recommended | Alternatives |
|---|---|---|---|
| Q-N2 (red team) | openconf alone misses the s-cis diene class that CANON ADR-0025 exists for. The red team measured 0 s-cis members on butadiene and 1,3-dimethoxybutadiene at windows 10 and 100. What does the minima default mean? | **A: union.** eta's two-pass ETKDG pool plus openconf members, compared by origin after the engine. ADR-0025 stays intact; openconf still runs by default on every minimum | B: openconf only, with a new ADR superseding ADR-0025's two-pass rule (dienes lose their s-cis conformers) |
| Q-R1 | Q-O3 B makes TM minima plannable, but the chosen MIT structure is a TS, so v0.10.0 has no TM **minimum** to run on real engines | **A:** prove GW-1 + openconf minima offline (fake engine; the Cu TS atoms bound as a minimum, plus a small synthetic complex). The first real-engine run is v0.10.3's 4atrans, where the case adds an openconf arm reported beside the seeds-only literature arm | B: relax the re-located Cu TS downhill on UMA and use the reactant-side complex as a computed minimum (a new novel output). C: bring Martínez 2022 4atrans in now (article CC BY 4.0; SI no licence stated; v0.10.1 Q-D2 A rule) |
| Q-R2 | openconf cannot handle a molecule (sanitize failure, zero samples) | **A:** no automatic fallback. A closed, recorded code. A TS template falls through to the next template (ADR-0050 allow-list). A species node fails with the reason, and the message names `sampler: etkdg`. Under the union default a minimum still has its ETKDG members, so only an openconf-only plan can fail this way | B: automatic ETKDG fallback, recorded (`sampler_used: etkdg_fallback`) |

## 1. Introduction & Goals

**Problem.**
- **eta samples conformers only by ETKDG distance geometry.** That embedding rebuilds the molecule from
  bond orders, so:
  - proline_N's anchor embeds 0/10, and Tier 5's proline O/N pair is never gated;
  - a metal minimum cannot even be bound (`DetermineBonds` has no d-block valences).
- **Frozen atoms are implicit.** A template's `constrained_core` is frozen in the pre-relaxation and anchors
  the sampler, but nothing says which atoms *must* be frozen. Selectivity-controlling atoms are frozen only
  by an author's choice.

**Solution.**
1. openconf 0.0.21 becomes a core dependency and part of the default search.
   - Minima: union pool (two-pass ETKDG + openconf).
   - TS ensembles: openconf's frozen-pose search from the seed, with the frozen atoms held.
   - Downstream is unchanged.
2. **Frozen atoms** (TJ's definition) are computed, declared through `selectivity_atoms`, recorded, and used
   wherever eta freezes atoms around a TS.
3. **Graph-identity species** (GW-1) make metal minima plannable, searched by openconf from their seed.
4. Tiers 1–5 rerun on the new default. The proline_N check and the Cu TS reproducibility example are
   reported. Phase 3 deltas go to TJ.

### Goals (each gated in §8)

- G1 Dependency, adapter, determinism, RNG isolation (R1).
- G2 Frozen atoms (R2–R3).
- G3 New defaults for minima (R4–R6) and for TS ensembles (R7–R10), dump-stable plans, ETKDG kept as an option.
- G4 Metal species and large-complex caps (R11–R12).
- G5 Reruns, proline_N, Cu TS, Phase 3 (R13–R18).
- G6 Docs and verdict (R19–R21).

## 2. Confidence Mandate

**Score: 5/10.**

**Held down by:**
1. **Fixture churn and TJ's review load.** The flip changes every Tier 1–5 result and the unit/integration
   tests that pin default-pool outputs (PM7).
2. **Ensemble breadth on eta's hard case.** With the frozen atoms, openconf gave proline_N 1–4 samples (red
   team H-5). The check may come back "not handled", and that answer is valuable either way.
3. **Automorphism caps at 95–100 atoms** (H-6): new code on a crash path.
4. **The Cu TS has no reaction metadata, and is optimised on eSEN, not on eta's engines** (M-9). It must be
   re-located before it means anything.
5. **GW-1** is about 10 `src/` files on the species path.

**Held up by:**
- the verified licence closure;
- a wheel equal to the tag;
- determinism measured across both numpy forks (red team L-3);
- exact frozen-atom and metal pinning;
- sanitize passing on proline_N (red team H-5);
- ADR-0025 intact under the union default.

## 3. Scope

**In:** R1–R21, in 6 slices (§5.8).

**Out:**
- the `conformers search` command;
- GW-2 metal bond perception (v0.10.4);
- charged species (v0.10.4);
- CREST and racerTS;
- the pinned-bounds code, which R17 decides;
- frozen atoms on minima (R3 note);
- Membrizard (a future design tool only);
- v0.10.1–v0.10.5 case data.

## 4. User Stories (Atomic)

- **US-1** As TJ, I see every Tier 1–5 assertion row, v0.9.0 (ETKDG) → v0.10.0, per tier and engine on one
  page, and approve or reject each changed fixture.
- **US-2** As TJ, I see in one reported row whether proline_N now gets openconf-sourced TS members, with the
  per-preset counts.
- **US-3** As TJ, I see eta re-locate openconf's Cu TS on UMA and GFN2, its frozen atoms per atom with
  their reasons, and its ensemble. There is no crash at the automorphism cap.
- **US-4** As a plan author, I declare `selectivity_atoms` on a TS template and see the computed frozen atoms
  in the record. The TS sampler choice is one plan-wide `ensemble_options` setting.
- **US-5** As a plan author, I bind a metal complex as `identity: perceived_graph` with a seed, and openconf
  searches it from that seed.
- **US-6** As a maintainer, I can get the v0.9.0 sampler back with `sampler: etkdg`.

## 5. Technical Specifications

Contracts are the architect's proposal. Resolve measures blast radius with
`python3 .agents/scripts/hyper_ledger.py impact --files <paths>`.

### 5.1 Dependency and adapter (slice 01)

**R1.**

**Dependency (Q-O1 A).**
- `openconf==0.0.21` in `dependencies`; `requires-python = ">=3.12,<3.14"`. The lock is regenerated in the
  same commit (L-4).
- PM6: the lock changes only openconf and the removed `< '3.12'` forks. Any version move on 3.12 is
  stop-and-report.
- Licence-inventory row: openconf MIT; closure numpy / rdkit 2026.9.2 / Pillow (L-1); CSD-derived torsion
  statistics as redistributed in RDKit, BSD-3 (L-2).
- README Installation says Python 3.12–3.13. CHANGELOG has a **Breaking** section.

**Adapter `eta_rxncat.conformers.openconf_sampler`** (pure; public openconf names only).
- **Input contract:** an RDKit mol with explicit H and `NoImplicit` on every atom (L-5), in eta's atom order.
- `search_minimum(mol, settings)` and `search_from_pose(mol, frozen, settings)` return coordinates,
  `ff_energy_kcal_mol` (provenance only) and `generated_before_truncation` (M-2).
- **Settings** are built from the flat keys (R4).
  - `pool_max = max(preset.pool_max, max_out)` unless `openconf_pool_max` is set.
  - `max_out > pool_max` is refused at plan validation (`openconf_max_out_exceeds_pool`, M-4).
- **Determinism (H-3).**
  - One seed: the path's existing seed (`ConformerOptions.seed` or `TSEnsembleOptions.random_seed`). Under
    openconf it must be ≥ 1 (`openconf_seed_not_positive` at validation).
  - `num_threads = 1`, fixed.
  - The adapter saves and restores `random` and `np.random` global state in a `finally`.
  - It is not thread-safe: one call at a time per process (docstring).
  - Tests: byte-equal over two calls; the global RNG state is unchanged across a call; seed 0 is refused.
- **Version guard and keying.**
  - The guard reads `importlib.metadata.version("openconf")`; a mismatch is `openconf_version_mismatch`.
  - The openconf version and rdkit version are keyed into every openconf stage.
- **Errors** map to closed codes: `openconf_sanitize_failed`, `openconf_no_conformers`,
  `openconf_atom_order_changed`, `openconf_error:<Class>`.
- **Exit plan (L-7):** exact pin plus the lock hash. An upgrade is its own slice. The fallback is vendoring
  the MIT package with its notices.

### 5.2 Minima: union default (slice 02)

- **R4 Flat keys (H-2) and dump stability (H-1).**
  - `ConformerOptions` gains:
    - `sampler: Literal["union", "openconf", "etkdg"] = "union"`;
    - `openconf_preset` (default `"ensemble"`, or PM5's choice);
    - `openconf_max_out`, `openconf_pool_max`, `openconf_n_steps`, `openconf_energy_window_kcal_mol`.
  - All are scalars, so plans write them in `conformer_options`. Each is **omitted from
    `as_stage_options()` and from every dump at its default**.
  - `openconf_*` keys with `sampler: etkdg` are refused (`openconf_option_with_etkdg`).
  - Stage keys:
    - `sampler: etkdg`: the stage options are exactly v0.9.0's.
    - `union` / `openconf`: the openconf and rdkit versions are added.
  - Under seeds-only (v0.10.1 R23, at the rebase) there are no sampler keys at all.
  - A new unit test re-dumps every committed plan and fixture (YAML and JSON) under `tests/fixtures/` and
    `tests/e2e/data/` and asserts byte equality.
  - The ADR states that it widens ADR-0041's exception to the sampler keys.
- **R5 Pool contract (H-4).**
  - `union` (default): seeds first (never removed), then the two-pass ETKDG members exactly as v0.9.0 builds
    them (ADR-0025), then openconf members (`origin="openconf"`), then eta's pre-dedup over the whole pool.
  - `openconf`: seeds, then openconf members. ETKDG is not run. `n_embed` / `torsion_free_pass` set
    non-default are refused.
  - `etkdg`: v0.9.0 exactly.
  - Stage key (L-6): `union` keeps `species.py:657` (first `etkdg` member); `openconf` keys on the first
    openconf member (named code change).
  - Butadiene unit test: the union pool contains s-cis members.
  - ADR (proposed): "openconf joins the default minima pool as a union with two-pass ETKDG; ETKDG-only and
    openconf-only are keyed options" (amends ADR-0025 only by addition).
- **R6** Downstream is unchanged: engine optimisation of every survivor, topology audit, dedup, mirror
  degeneracy, window, weights. Fake-engine species tests run on the new default.

### 5.3 Frozen atoms, TS default and caps (slice 03)

- **R2 Frozen atoms (TJ, Q-O5).** For a TS template bound to a seed, the frozen atoms are the union of:
  1. the **active atoms**: every forming-bond atom and the template's `constrained_core`;
  2. the **face closure**: c, p, a and b of every defined forming-bond end, as `forming_bond_configuration`
     uses them, so every sample keeps the seed's face by construction;
  3. the declared **`selectivity_atoms`**: atoms not in 1 or 2 that control selectivity (facial or
     otherwise) or product outcome, such as an H-bond organiser or a stereodirecting group.

  Each atom is recorded once, with all its reasons (`active`, `face_closure`, `selectivity`).
- **R3 Schema, validation and use.**
  - **Checked at `2f7b09c`; none of the existing fields can carry this:**
    - `MolecularState.active_atom_indices` feeds the TS validation's active-core kinetic-energy fraction
      (ADR-0035/0047). Widening it would loosen that gate.
    - `TSTemplateBinding.constrained_core` would hide *why* an atom is frozen.
    - `StageConfig.frozen_atom_indices` receives the set but does not declare it.
  - **New field:** `TSTemplateBinding.selectivity_atoms: list[NonNegativeInt] = []`, omitted from the dump
    while empty (as `spectator_rings` is), so `plan_sha256` is unchanged.
  - **Recorded:** the computed `FrozenAtoms` (indices and reasons) goes into RunData v1 per TS node, additive
    (ADR-0049), and into the review bundle's TS table.
  - **Validation codes, at bind:** `selectivity_atom_out_of_range`, `selectivity_atom_duplicate`,
    `frozen_atoms_cover_all`.
  - **Used** by the TS sampler (R7), the ensemble pre-relaxation (`constrained_preopt` gets the frozen
    atoms), and the run-plan template-graft relaxation. Today these call sites pass `constrained_core` in
    `ts_ensemble.py`, `ts_fallback.py`, `mapping/relax.py` and `orchestrator/species.py`; resolve lists them
    exactly.
  - EnumerationPlan (v0.7.0) templates get parts 1 and 2. A declared field there is a follow-on, recorded
    in DISCREPANCIES.
  - **Minima:** no v0.10.0 step freezes atoms in a minimum. The ADR says the concept applies when one does.
  - **Lore (proposed by the slice, approved by TJ with `/hyper-lore-approve`):** ADR "Frozen atoms: TS
    active atoms plus atoms that control selectivity or product outcome", quoting TJ's Q-O5 text verbatim.
    No verb mints `origin: user-decision`, so it is PROPOSED with TJ's words as the decision, and approval
    makes it CANON. TJ also sees the design on the Phase 3 page.
- **R7 TS sampler default.**
  - `TSEnsembleOptions` gains the same flat keys, with `sampler: Literal["openconf", "etkdg"] = "openconf"`,
    all omitted at their defaults (H-1). Selection is **plan-wide** through `ensemble_options` (H-2).
  - `sample_ts_conformers` builds **one** molecule of the whole seed: the perceived graph without forming
    bonds; `NoImplicit`; per-fragment bond orders from `DetermineBonds`, falling back to single-bond
    connectivity on failure, which covers metal fragments (M-5).
  - It calls `search_from_pose` with the frozen atoms (R2). Samples get `source = "openconf:<k>"`.
  - Then everything is unchanged: core reset, pre-dedup, pre-relax, P-RFO, gates, connectivity, face check
    (ADR-0042), merge (ADR-0044).
  - The default preset is chosen by PM1 over all presets on proline_N (H-5).
  - `n_embed`, `n_perturb` and `perturb_sigma_angstrom` apply only to ETKDG, whose stage options stay v0.9.0's.
- **R8 Record.** Per sample: `ff_energy_kcal_mol`. Per ensemble: `generated_before_truncation`. For metal
  seeds, `openconf_max_out = openconf_pool_max`, or the record flags "truncated by FF energy" (M-2).
- **R9 ADR** (proposed): "openconf frozen-pose search is the default TS sampler; it holds the frozen atoms;
  samples are deterministic and uncached" (amends ADR-0043).
- **R10 Failures and caps (Q-R2 A, H-6).**
  - openconf faults are template faults on ADR-0050's allow-list, so the node falls through to its next
    template.
  - `ConformerInputError` at the 100k-automorphism cap, and any `GetSubstructMatches` result that reaches its
    `maxMatches`, become the recorded per-node outcome `dedup_capped`. The plan continues.
  - For metal inputs, dedup automorphisms come from the H-suppressed graph.
  - Unit tests at about 100 atoms (a methyl-rich phosphine complex).
  - The offline **proline_N test**: the committed seed `N_Anti_12` with the R2 frozen atoms gives ≥ 1
    `openconf:` sample, faces kept, frozen atoms byte-equal.

### 5.4 Metal species, Cu TS data, tier delta (slice 04)

- **R11 GW-1** (v0.10.3 amendment 1 §3, under amendment 2: no perception change). One change for the new
  default:
  - `SpeciesBinding.identity: Literal["smiles", "perceived_graph"] = "smiles"`, omitted at its default.
  - Graph key `graph:<sha256-12>` from today's `perceive_bonds`.
  - Seed check by isomorphism (`seed_graph_mismatch`); σ from bonds; g = 1.
  - A metal under `identity: smiles` is refused (`metal_requires_perceived_graph`).
  - **Changed from v0.10.3:** `perceived_graph` needs ≥ 1 seed, not seeds-only.
    - `union` and `openconf` search from the first seed with openconf; for a metal seed openconf adds TM moves
      and keeps the input seed.
    - The ETKDG part is refused (`etkdg_needs_smiles`). So `union` on `perceived_graph` runs as `openconf`,
      recorded.
  - The topology audit is **record-only** for metal species (`topology_policy: report`), with flipped pairs
    listed (M-3; TJ Q-U1 A).
  - Dedup on metal species uses H-suppressed automorphisms (R10).
  - GW-1's ADR "species identity without SMILES" is PROPOSED.
- **R12 Capped σ (H-6).** σ at the cap is `1`, recorded `provisional` with the reason, and thermo proceeds.
  Tested at ≥ 95 atoms.
- **R13 Tier delta (offline).** Tier 1–5 plan files are unchanged (R4). The five-tier harness gains a `delta`
  step: per tier × engine, `tier_delta.json` lists each assertion row's v0.9.0 value and outcome (from the
  promoted `tests/fixtures/v0.9.0/`) beside v0.10.0's. Candidates are never read.
- **R14 Cu TS (M-9).** In `tests/e2e/data/openconf_cu/`:
  - `hydrocupration_ts.xyz`, byte-exact from openconf tag v0.0.21. The file was added in `73090f0` and is a
    test fixture, not in the wheel.
  - `SOURCES.md` records:
    - the repo URL, tag, commit and sha256;
    - the MIT notice (Rowan / Corin Wagen);
    - "optimised with OMol25 eSEN-small; no paper; a reproducibility example, not a literature comparison";
    - the eSEN/OMol25 output terms (PM9).
  - No literature values; nothing is cited as a paper.
  - A **TS-only** plan (`reactant_node_ids: []`, PM8) for GFN2 and UMA:
    - the TS node's own seed search (P-RFO and the unchanged gates) **re-locates** the eSEN structure on
      eta's engine;
    - forming bonds come from PM4's imaginary mode on UMA;
    - `constrained_core` is Cu plus the forming-bond atoms;
    - `selectivity_atoms` is empty, because no source names any and eta invents no chemistry;
    - `topology_policy: report`;
    - an explicit `openconf_max_out` from PM4 (M-8).

### 5.5 Heavy reruns and Phase 3 (slice 05)

- **R15 Run order** (host queue, SR-2; the cheapest decisive runs first):
  1. Tier 5, GFN2 then UMA. The proline_N result goes to the lead as soon as it exists.
  2. The Cu TS, GFN2 then UMA.
  3. Tiers 1–4, GFN2.
  4. Tiers 1–4, UMA.

  Every command carries the PM5 `openconf_max_out`. Candidates are committed alone (ADR-0027), each run with
  its `tier_delta.json`. A cap kill is stop-and-report.
- **R16 Gates.**
  - **Gated:**
    - determinism (R1);
    - frozen atoms byte-equal before the reset;
    - each Tier row's gate exactly as v0.9.0 defines it, on the new default. A pass that becomes a fail is a
      finding for TJ, never a tuned window;
    - the Cu TS re-locates on UMA and passes the TS gates.
  - **Reported:** every v0.9.0 → v0.10.0 change, the walls, and the member counts by origin.
- **R17 proline_N check (Q-O6 C, H-5)**, reported. In Tier 5 with the default, on UMA and GFN2, record:
  - (a) the number of `openconf:` samples;
  - (b) how many of them re-search to a member that passes the unchanged gates on the seed's face, counted
    even if merged, and reported separately from the distinct count;
  - (c) whether the proline O/N gap becomes computable;
  - (d) PM1's per-preset sample counts.

  `ACCEPTANCE_RESULT.json` row `proline_n_openconf` is `handled` iff (b) ≥ 1 on UMA.
  - Handled: the lead records that pinned-bounds is dropped.
  - Not handled: a TJ row asks where pinned-bounds goes.

  The release proceeds either way. The numbers are also what TJ would use to reopen CREST.
- **R18 Phase 3.** One TJ row lists:
  - every changed fixture (Tier candidates against v0.9.0, plus PM7's unit/integration re-pins);
  - the Cu TS candidates;
  - the frozen-atom design.

  The advisor builds the page. Only TJ promotes to `tests/fixtures/v0.10.0/`. v0.9.0's fixtures stay as
  v0.9.0's record.

### 5.6 Docs and verdict (slice 06)

- **R19 Citations.**
  - openconf as software: Wagen, C. openconf (Rowan), version 0.0.21, github.com/rowansci/openconf, commit
    `fdc1af5`, MIT. No paper.
  - Guba, Meyder, Rarey, Hert, *J. Chem. Inf. Model.* **2016**, *56*, 1–5, DOI `10.1021/acs.jcim.5b00522`.
  - Halgren, *J. Comput. Chem.* **1999**, *20*, 720–729, DOI
    `10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`.
  - Already cited, and re-cited in the tutorial: Riniker & Landrum 2015 (ETKDG), Halgren 1996 (MMFF94),
    Rappé 1992 (UFF), Cheong & Houk 2004.
  - The Cu TS cites no paper; its SOURCES says why.
  - Any ΔG cites Grimme 2012.
- **R20 Tutorial** `docs/tutorials/openconf-conformers.md` (GFN2, small `openconf_max_out`):
  - the union default and the keyed alternatives;
  - frozen atoms (TJ's definition, worked on proline_N, with `selectivity_atoms`);
  - a metal species with `identity: perceived_graph`;
  - the Cu TS;
  - limits: FF energies select openconf's output but are never reported or used; proline_N's result as
    measured.

  An E2E runs its blocks verbatim. Its prose is drafted while slice 05 runs.
- **R21 Verdict.**
  - 0.10.0, CHANGELOG "Breaking" (Python 3.11 dropped; default search changed; results differ from v0.9.0).
  - README features and roadmap line.
  - DISCREPANCIES.
  - The scrubbed design export of this draft and the RedTeam_Report.

### 5.7 Mission rules (every slice)

- **SR-1** Scrub gate: `python3 tools/publish_scrub.py` exits 0; proofs use placeholders; commit messages
  carry no queue ids, seat addresses or home paths.
- **SR-2** Heavy runs: `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <name>
  --rig eta-rxncat-hacf --ram-mb <N> -- bash -c '<hostcheck> && timeout <s> <cmd>'`.
  - UMA 6144; GFN2 4096 inside its `MemoryMax=3G` scope; CPU suite 4096. No `--gpu`.
  - A cap kill is stop-and-report. Exit 75 is a retry, never a verdict.
- **SR-3 (M-6)**
  - In the main checkout, always `uv run --no-sync`. The only sync is
    `uv sync --extra gpu --extra mlip-uma --extra opt-geometric`, after slice 01's lock change.
  - Worktree runs use `PYTHONPATH=<wt>/src` with the main `.venv` python. Never run `uv` inside a worktree.

### 5.8 Slices (6; one builder, one at a time)

| # | Slice | Heavy | Depends | One line |
|---|---|---|---|---|
| 01 | openconf-dependency-adapter | no | — | R1: py ≥ 3.12, pin + lock, licence row, adapter, seed ≥ 1, RNG save/restore, guard |
| 02 | minima-union-default | no | 01 | R4–R6: flat keys, dump-stable serializers + byte-equality test, union pool, s-cis test, ADR |
| 03 | frozen-atoms-ts-default-caps | no | 01 | R2–R3, R7–R10: frozen atoms + lore, openconf TS default, metal fragments, automorphism caps, proline_N test, ADR |
| 04 | metal-species-cu-data-tier-delta | no | 02, 03 | R11–R14: GW-1 + capped σ, Cu TS files and TS-only plans, harness delta step |
| 05 | heavy-reruns-phase3 | **yes** | 04 | R15–R18: T5 → Cu → T1–4 GFN2 → T1–4 UMA; proline_N row; Phase 3 row |
| 06 | tutorial-docs-verdict | no | 05 + TJ's Phase 3 | R19–R21; tutorial prose drafted during 05 |

**Parallel:**
- 02 and 03 are independent after 01. One can build while the other is in audit.
- Resolve's PMs can run before compile, in a host gap.
- 06's prose can be drafted during 05.

**Critical path:** 01 → 02/03 → 04 → 05 → 06.

**Descope order** if 12-06T02:00Z is at risk (the lead's call, said to TJ, never silent):
1. Tiers 1–4 UMA rerun → a follow-up;
2. GW-1 (R11) back to v0.10.3, keeping R12;
3. the delta step's page → plain JSON.

### 5.9 Pre-build measurements (resolve; none run by the architect)

- Scratch goes under `<home>/.cache/eta-rxncat-tmp/`.
- Build a scratch venv from the lock: `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --locked --extra gpu --extra
  mlip-uma --extra opt-geometric` in a scratch clone, then `uv pip install openconf==0.0.21` into it.
- Code comes from a worktree at `2f7b09c` via `PYTHONPATH`.
- Heavy runs go through SR-2.

| Id | Question | Command shape |
|---|---|---|
| PM1 | proline_N: openconf pose search with the R2 frozen atoms, **all 7 presets** at windows 10 and 100: samples, faces kept, frozen drift → TS default preset (red team H-5 has partial numbers) | `python3 <scratch>/pm1_proline.py <wt>/tests/e2e/data/e2e9/t5.uma.plan.yaml` (CPU seconds) |
| PM2 | TM determinism across numpy 2.4.6 / 2.5.5 on the Cu TS (organic is already measured, L-3) | the PM3 script under two scratch envs |
| PM3 | Cu TS: the `NoImplicit` single-bond mol sanitizes; openconf samples and wall; automorphism count of the full and H-suppressed graphs against the 100k cap and `maxMatches=1000` | `python3 <scratch>/pm3_cu.py <openconf-tag>/tests/data/hydrocupration_ts.xyz` |
| PM4 | Cu TS on engines: re-locate it (P-RFO + gates) on UMA and GFN2; one imaginary mode; which bonds it stretches; walls per member → `openconf_max_out` | `hacf-host.py job run --job pm4-cu-uma --rig eta-rxncat-hacf --ram-mb 6144 -- bash -c '<hostcheck> && timeout 3600 <cmd>'`; GFN2 `--ram-mb 4096` in its scope |
| PM5 | Pool sizes: union vs v0.9.0 ETKDG survivors for every Tier 1–5 species (offline count); then one Tier on GFN2 for a wall → rerun budget and the minima `openconf_max_out` | offline script; `hacf-host.py job run --job pm5-t1-gfn2 --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && timeout 3600 <cmd>'` |
| PM6 | `uv lock` after R1: only openconf and the removed `< '3.12'` forks | `uv lock` in a scratch clone; `git diff --stat uv.lock` |
| PM7 | Which tests and fixtures pin default outputs. Run the CPU suite on a scratch default flip and classify each failure: (a) tests ETKDG itself → `sampler: etkdg`; (b) a historical per-release E2E record → pin `sampler: etkdg` test-side; (c) default behaviour → re-pin, listed for TJ | `hacf-host.py job run --job pm7-cpu --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && <pytest from the scratch venv, PYTHONPATH=<wt>/src>'` |
| PM8 | A TS-only plan (`reactant_node_ids: []`) runs end to end on the fake engine at `2f7b09c` (v0.10.3 noted an empty-reactant issue, H-R1) | offline script |
| PM9 | The OMol25 / eSEN-small model terms: do they restrict use or redistribution of outputs (the Cu TS coordinates)? Read the files, not a summary | read the model card and licence at their source; record the URL and text in SOURCES |

**Stop-and-report before compile:**
- PM1 shows sanitize failure or zero samples on proline_N.
- PM6 shows a version move on 3.12.
- PM4 shows the Cu TS does not re-locate to one imaginary mode on UMA.
- PM9 restricts reuse.

Each goes to the lead, and the lead takes it to TJ.

## 6. Negative Constraints

- openconf's FF energies select its output. eta never reports, windows, weights or thermo-uses them (M-2).
- DO NOT import openconf private modules. DO NOT run it multithreaded, with seed < 1, or without restoring
  the global RNG (H-3).
- DO NOT widen `active_atom_indices`, change a TS gate threshold or tune a Tier window to absorb a change.
- DO NOT fall back to ETKDG automatically (Q-R2 A). DO NOT drop the ETKDG passes from the minima default
  (Q-N2 A).
- DO NOT change `perceive_bonds` (GW-2 belongs to v0.10.4). DO NOT bind charged species.
- DO NOT invent `selectivity_atoms` or reaction metadata for a structure without a source.
- DO NOT touch v0.10.1–v0.10.5 case data. DO NOT read `spec/archive/` or `tests/candidate_outputs/` in stage
  work (v0.9.0's promoted fixtures are readable). No PDFs. Never open Eta_Scripts/nMap.
- No heavy work outside SR-2. No `--gpu`. No syncing `uv run`.

## 7. Risks & Mitigation

| Risk | Mitigation |
|---|---|
| Every result changes, and TJ's review load grows | One delta table per tier × engine; the page leads with rows whose outcome changed |
| A Tier pass flips to fail | Reported as a finding, never tuned; TJ decides per row |
| openconf adds members, so walls grow | PM5 budget, explicit `openconf_max_out`, the R15 order, the §5.8 descope order |
| proline_N stays "not handled" | Reported. Pinned-bounds returns, and TJ is asked where. CREST can be reopened with the numbers |
| Automorphism caps at 95–100 atoms | Slice 03 owns them, with tests at about 100 atoms |
| The Cu TS doesn't re-locate on eta's engines | PM4 stop-and-report, before compile |
| openconf v0.0.x churn | Pin, guard, keyed version, public API only, vendoring fallback |
| GW-1 size | Its own part of slice 04; descopable back to v0.10.3 |

## 8. Success Metrics

- **G1:** the base licence gate exits 0 listing openconf 0.0.21 MIT. Adapter tests green: determinism, RNG
  restored, seed 0 refused, NoImplicit, pool_max.
- **G2:** frozen-atom tests cover each reason and each validation code. The lore proposal is filed.
- **G3:**
  - The dump byte-equality test is green over every committed plan and fixture.
  - The butadiene s-cis test is green.
  - The ETKDG path's stage options equal v0.9.0's.
  - The proline_N offline test gives ≥ 1 `openconf:` sample.
  - The CPU suite is green with PM7's re-pins.
- **G4:** GW-1 fake-engine tests pass. Caps are recorded, never crash, at about 100 atoms.
- **G5:** `ACCEPTANCE_RESULT.json` has `tier_delta` for 5 tiers × 2 engines, `proline_n_openconf` and the Cu
  TS rows, plus TJ's Phase 3 answer.
- **G6:** the tutorial E2E is green, scrub exits 0, and the verdict files exist.

## 9. Conflicts (summary; full note in `CONFLICTS_rev1.md`)

- **Pinned-bounds:** decided by R17. If handled, it is dropped. If not, TJ is asked where; the v0.10.2 slot is
  the default answer.
- **CREST:** shelved (TJ). The verdict reports proline_N's numbers.
- **v0.10.3:** GW-1 and both carries move here. v0.10.3 shrinks to its Ru case in 4 slices. Its 4atrans uses
  `perceived_graph` from v0.10.0, seeds-only for the literature comparison, plus an openconf arm if Q-R1 A.
- **v0.10.1 rebase:**
  - Its CPA case is seeds-only on every node and the ensemble, so no sampler runs.
  - Its fixtures change only through:
    1. stage keys or dumps carrying sampler keys (R4 omits them at their defaults and under seeds-only);
    2. a frozen-atom step on its TS seeds (the larger frozen set) if any of its TS paths pre-relaxes or grafts.
  - Its unit tests that run non-seeds-only default species paths with a fake engine **will** change if they
    pin pool outputs.
  - All of this is verified at the rebase by rerunning its gates and diffing `scheduler_run.json`. Every
    change is a Phase 3 delta for TJ.
