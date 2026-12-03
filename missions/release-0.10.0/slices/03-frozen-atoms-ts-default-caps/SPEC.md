---
id: OPR.0.10.0.3
slice: 03-frozen-atoms-ts-default-caps
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Make frozen atoms (active, face closure, selectivity_atoms) a computed, recorded set used by the TS sampler and pre- and graft relaxation, make openconf frozen-pose samples the TS default with a recorded organic fallback and clear metal failure, and record automorphism caps with metal-safe dedup."
depends_on: [OPR.0.10.0.1, OPR.0.10.0.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: null
parent: null
hacf_touches: ["src/eta_rxncat/conformers/**", "src/eta_rxncat/core/**", "src/eta_rxncat/orchestrator/**", "src/eta_rxncat/mapping/**", src/eta_rxncat/thermo/_geometry.py, "src/eta_rxncat/review/**", "tests/unit/**", "tests/integration/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Frozen atoms, the openconf TS default and recorded automorphism caps

## Intent

Make frozen atoms a computed, declared and recorded project concept (TJ Q-O5: active atoms + face
closure + `selectivity_atoms`) used by the TS sampler, ensemble pre-relaxation and run-plan graft
relaxation; make openconf's frozen-pose search, samples only, the TS ensemble default (TJ Q-T2 B) with
the recorded organic fallback and clear metal failure; and turn the automorphism cap into a recorded
outcome with metal-safe dedup (mission R2, R3, R7–R10, T5, T6, T7, T10; G2, G3; US-2, US-4; red team
H-2, H-5, H-6, H-B, H-D, M-c, M-i, L-c; lead rulings C-1, H-C, H-D).

Context the builder needs:
- **Frozen atoms (R2).** For a TS template bound to a seed: (1) active = forming-bond atoms ∪
  `constrained_core`; (2) face closure = c, p, a, b of every defined forming-bond end as
  `forming_bond_configuration` uses them; (3) declared `selectivity_atoms`. `FrozenAtoms` = ascending
  indices + per-atom reasons (`active`, `face_closure`, `selectivity`), each atom once.
- **Schema (R3).** `TSTemplateBinding.selectivity_atoms: list[NonNegativeInt] = []`, omitted while empty
  (`run_plan_models.py:175` precedent). `active_atom_indices` unchanged (`run_plan.py:380`).
  `BoundTSTemplate` gains `frozen_indices` beside `core_indices` (`run_plan.py:137, 390`). Bind codes
  `selectivity_atom_out_of_range`, `selectivity_atom_duplicate`, `frozen_atoms_cover_all`. Recorded per TS
  node in the scheduler record, RunData v1 (additive) and the bundle TS table.
- **Use sites at `2f7b09c` (pass the frozen set, not the core):** `scheduler.py:1055` → the ensemble;
  `ts_ensemble.py:565` (`sample_ts_conformers`; its core reset resets the frozen set);
  `ts_ensemble.py:569` (`_PreRelax`, `constrained_preopt` `frozen_atom_indices`, and
  `relax_constrained_core` at `:397`); the run-plan graft path (`run_plan.py:732` still writes
  `constrained_core`; the frozen set is recomputed at bind). EnumerationPlan templates get parts 1 + 2.
  **Never in P-RFO** (L-c). ADR-0032's displacement check applies to the frozen set.
- **TS default (R7, Q-T2 B).** `TSEnsembleOptions` (`selectivity_models.py:93`) gains the flat keys,
  `sampler = "openconf"` and slice 02's `openconf_torsion_supplement` (default `diene_v1`, TJ Q-T1b A,
  passed to `search_from_pose` through `torsion_library=`), all omitted at defaults; plan-wide. Under openconf: one mol of the whole seed
  via slice 01's `build_openconf_mol` (perceived graph, forming bonds removed), `search_from_pose` with
  the frozen atoms, sources `openconf:<k>`, **no perturbations, no ETKDG embeds** (`n_embed`,
  `n_perturb`, `perturb_sigma_angstrom` unused under openconf, kept in dumps; they drive the ETKDG path
  and the fallback). Everything after sampling unchanged (pre-dedup, pre-relax, P-RFO, gates,
  connectivity, face check ADR-0042, merge ADR-0044). `TSEnsembleResult` gains `sampler_used` /
  `sampler_fallback_reason` / `torsion_supplement` / `torsion_supplement_sha256` as slice 02 defined them. Extend slice 02's byte-equality test to
  `TSEnsembleOptions` / `TSEnsembleResult` dumps.
- **PM1 (Task 2, CPU seconds, scratch venv outside the repo):** all 7 presets on `N_Anti_12`
  (`tests/e2e/data/e2e9/xyz/`) with the R2 frozen atoms, windows 10 and 100. Pick the TS default
  `openconf_preset`: most distinct samples with frozen drift 0 and faces kept; ties to the smaller wall.
  Table in the proof.
- **Record (R8).** Per sample `ff_energy_kcal_mol`; per ensemble `generated_before_truncation`; metal
  seeds default `openconf_max_out = pool_max`, an explicit plan value wins, `truncated_by_ff_energy`
  when exceeded.
- **Failures (R10, T7).** Organic TS: a trigger code → v0.9.0's per-fragment ETKDG + perturbations,
  `sampler_used: etkdg_fallback` + reason. Metal TS: `stopped:openconf_failed:<code>` (ADR-0050's
  allow-list unchanged, so it stops). Automorphism cap: `ConformerInputError` from
  `thermo/_geometry.py` `automorphisms` → recorded per-node `dedup_capped`, plan continues. Metal inputs:
  H-suppressed automorphisms, heavy-atom RMSD, `rmsd_heavy_atom_only: true` (T10).
- **Tests.** Each frozen reason and bind code; frozen atoms byte-equal before the reset; no
  `perturb:`/`fragment_embed:` source in an openconf ensemble; fallback (organic) and stop (metal); caps
  at ~100 atoms (a synthetic methyl-rich phosphine complex); **proline_N offline**: `N_Anti_12` gives ≥ 1
  **distinct** `openconf:` sample after pre-dedup against the seed, faces kept, frozen byte-equal;
  **PM2 (replanned, mission T17; slice 01 audit F2):** the Cu TS `search_from_pose` is byte-equal
  within each numpy fork (two calls in one fork) and equal across the 2.4.6 and 2.5.5 forks within
  1e-6 Å per coordinate (the audit measured 1.1e-9 Å). Record the max |Δ| in the proof.
- **Donor–metal bonds (replanned, mission R10c/T18; slice 01 audit F4 option (a)).**
  `build_openconf_mol` (`src/eta_rxncat/conformers/openconf_sampler.py`, inside this slice's touches)
  adds a metal bond as DATIVE (ligand atom → metal) when the ligand atom is closed-shell in its
  ligand-only determination, and as SINGLE otherwise; the bonded pairs never change. Tests on the Cu TS:
  0 radical electrons on every P; P0/P1→Cu78 and C80/C81→Cu78 dative; Cu78–H79 single; R1c's
  planarity (< 0.1 Å) and frozen-atom tests still pass. Re-pin slice 01's tests that pin this build
  (radical count, sample count), with before and after in the proof. If sanitize, planarity or
  sampling fails, stop and report to the lead (no silent switch to "radicals accepted"). Do this
  before PM2, so PM2 measures the final build.
- **PM7 (TS part):** as slice 02's, for TS/graft/enumeration tests; v0.7.0/v0.8.0 E2E records are class
  (b) (mission T8).
- **Seat rules (mission §5 Slice rules SR-1…SR-7 are normative):** SR-1 scrub exit 0, placeholders,
  clean commit messages; SR-2 no heavy runs, CPU suite via the host line, exit 75 = resubmit; SR-3 never
  read `spec/archive/` or `tests/candidate_outputs/`; SR-4 seed ≥ 1, one thread, RNG restored, both
  numpy forks; SR-5 `uv run --no-sync`, index first, updater once, Write/Edit, named files, no push, the
  two footer lines, no co-author trailer; SR-6 verified citations; SR-7 clean room.

## 1. The Confidence Mandate

**Score: 9/10.** Every call site is located at `2f7b09c`; the red team measured openconf's pose search
on proline_N (sanitizes, 1–4 samples, zero frozen drift) and the Cu TS automorphisms (128 / 6144).
Residual: the proline_N offline test may give only a sample that pre-dedups onto the seed; that would
be a reported finding for the lead, not a tuned threshold.

## Mini-requirements

1. Frozen atoms are computed with reasons, validated at bind, recorded in the scheduler record, RunData
   and the bundle, and used at every listed site; P-RFO is unconstrained.
2. A plan without new keys samples TS ensembles with openconf only; `sampler: etkdg` reproduces v0.9.0's
   sampler; every committed TS-options dump is byte-equal.
3. Organic openconf failures fall back recorded; metal failures stop with `openconf_failed:<code>`.
4. The automorphism cap is a recorded outcome at ~100 atoms; metal dedup is heavy-atom and recorded.
5. proline_N offline gives ≥ 1 distinct `openconf:` sample; PM1 sets the TS preset; PM2 holds (byte-equal
   within a fork, 1e-6 Å across forks).
6. The metal build marks closed-shell donor bonds dative: no P radicals on the Cu TS, planarity kept.

## 3. Implementation Plan (Task List)

- [ ] `python3 .agents/scripts/hyper_codegraph.py index`.
- [ ] PM1 in a scratch venv; record the table and the chosen preset.
- [ ] `FrozenAtoms` + `selectivity_atoms` + bind codes; thread `frozen_indices` through the sites.
- [ ] `TSEnsembleOptions` keys + omission; openconf sampling branch; `sampler_used` on results.
- [ ] Fallback / stop; `dedup_capped`; metal dedup.
- [ ] Donor–metal dative bonds in `build_openconf_mol` + tests; re-pin slice 01's build pins.
- [ ] Tests (frozen, sampler, fallback, caps, proline_N, PM2 within/across forks); extend the byte test.
- [ ] PM7 (TS part) table.
- [ ] Required checks; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** widen `active_atom_indices`, freeze atoms in P-RFO, or change any TS gate threshold.
- **DO NOT** add perturbations or ETKDG embeds to the openconf path (TJ Q-T2 B).
- **DO NOT** add openconf codes to ADR-0050's allow-list.
- **DO NOT** invent `selectivity_atoms` for any committed plan.
- **DO NOT** change `perceive_bonds` or the minima path (slice 02).

## Proof contract

- [ ] Frozen-atom tests per reason and code; a fake-engine record and RunData excerpt with
      `FrozenAtoms` (requirement 1).
- [ ] The extended byte-equality test; an openconf ensemble's sources (requirement 2).
- [ ] Fallback and stop tests (requirement 3).
- [ ] Cap and metal-dedup tests at ~100 atoms (requirement 4).
- [ ] PM1 table and choice; the proline_N offline test output; PM2 within each fork and its
      cross-fork max |Δ| (requirement 5).
- [ ] The Cu TS build's bond types and radical counts before and after, and the re-pinned slice 01
      tests (requirement 6).

## Source material

- Mission §5 R2, R3, R7–R10, R10c, T5–T7, T10, T17, T18, PM1, PM2, PM7; slice 01's QA proof
  (`slices/01-openconf-dependency-adapter/proof/01-qa.md`, findings F2 and F4); ADR-0032, ADR-0035, ADR-0042, ADR-0043
  (proposed amend), ADR-0044, ADR-0047, ADR-0050; red team rev 0 H-5 and rev 1 H-B tables.

## Intent visual

N/A (non-visual slice; the bundle TS table gains the frozen atoms).

## Status

- compiled

## Dependencies

- OPR.0.10.0.1 (adapter, `build_openconf_mol`, the Cu TS file for PM2) and OPR.0.10.0.2 (its
  byte-equality test and `sampler_used` fields, which this slice extends). This slice may build while
  slice 02 is in audit, once 02 is committed.
