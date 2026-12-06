---
id: OPR.0.10.4.1
slice: 01-identity-gate
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Add one structure-identity rule (identity_check) and apply it to minima, TS seeds, TS samples, CREST starts and re-optimising refine levels against the SI graph, so an undeclared X-H change fails with a named reason and metal-heavy contacts are recorded, never gated, with additive records and every committed byte unchanged."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_topology_audit
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/topology_audit.py, src/eta_rxncat/orchestrator/species.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/orchestrator/refine.py, src/eta_rxncat/orchestrator/scheduler.py, src/eta_rxncat/orchestrator/reporting.py, src/eta_rxncat/orchestrator/ts.py, src/eta_rxncat/core/run_plan_models.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/enumeration_models.py, src/eta_rxncat/core/__init__.py, src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/schema/run_data.v1.schema.json, src/eta_rxncat/review/assets/eta-view.js, "tests/unit/**", tests/e2e/acceptance_record_v0100.py, tests/e2e/acceptance_record_v070.py, tests/e2e/loose_pucker_diagnostic.py, tests/e2e/test_acceptance_record_v070.py, tests/e2e/test_crest_stage.py, tests/e2e/test_t4_flexible_helpers.py, CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: The structure identity rule, its wiring and its records

## Intent

Add one identity rule, `identity_check`, and apply it at every comparison of an optimised structure with its SI structure's chemistry:
- minima, at every level;
- the TS seed vs SI on the main path;
- TS samples vs SI;
- the CREST start check;
- re-optimising refine levels.

Under it, an undeclared X–H change fails with a named reason, and metal–heavy contacts are recorded, never gated. The slice also adds the closed codes, the records and the page panel. Mission R1–R6 (TJ 12-05 ~21:15Z, Q-S1, Q-S2; RT-03, RT-06, RT-07, RT-13). CPU only, no engine.

**Context the builder needs** (re-derived by resolve at `b438fcd`; re-derive any `~` line that moved):

- **The rule.** Mission R1, all seven steps, verbatim.
  - Build it on `same_chemistry` (`orchestrator/topology_audit.py` ~63), which returns `exact`, `h_relabel` or one of `heavy_bonds_differ`, `h_not_single_parent`, `h_count_differs`, `protected_h_moved`. It already takes `ignored_pairs` and `protected_atoms`.
  - Contract: `identity_check(symbols, reference, found, *, forming, breaking, allowed_h_moves, protected) -> IdentityVerdict(passed, reason, h_moved, metal_contacts_formed, metal_contacts_lost, h_move)`, pure, no I/O.
  - Metal set = `contains_metal`'s (Z 21–30, 39–48, 57–80, 89–112). Metal–H pairs are **never** exempt.
  - `breaking` and `allowed_h_moves` arrive empty from every shipped plan; slice 02 adds the plan fields. Write the function to take them now, and test them directly.
- **Reference = the SI graph, never the seed end point:**
  - a SMILES minimum: the SMILES graph (`declared_bonds_from_smiles`, as today);
  - a `perceived_graph` minimum: the species' own `bonds`;
  - a TS: `perceive_bonds(template start)`.

  The seed end graph (`ts_ensemble.py` ~711 `seed_bonds`) stays the reference for face, orientation and dedup only.
- **Wiring (mission R2):**

  | Place | Today | Change |
  |---|---|---|
  | `orchestrator/species.py` ~572-614 | `report_only = self.spec.bonds is not None and contains_metal(...)`, ~594 | Narrows to metal–heavy only. X–H always gates whatever `topology_policy` says. Non-metal heavy follows `topology_policy`. |
  | `orchestrator/ts_ensemble.py` ~700-706 | The seed-vs-SI check runs only under `seed_checks` (default `False` at ~634 and ~1063; only `ts_fallback.py` ~464 sets `True`) | Run identity on the main path; a failure is `seed:identity_changed:<reason>`. |
  | `ts_ensemble.py` ~911-926 | samples checked against `seed_bonds` | Check against SI. The code becomes `identity_changed:<reason>`. |
  | `_crest_start_check` (~787) | against `seed_bonds` (M-1: refused 8 Ru TS_cis starts that had only lost a Ru contact) | Against SI, metal–heavy exempt. |
  | `orchestrator/refine.py` ~666-704 | an opt-kind or `ts_refine` level's `None` rule is not a failure | It withholds the row with `identity_changed:<reason>` (the level stays report-only, ADR-0047). |

  `ts_fallback.py` keeps `seed_checks=True` for its other checks, and its pre-relax check is unchanged.
- **RT-03.** A seed whose search failed (`seed_result.record is None`, `ts_ensemble.py` ~695) records `last_frame_identity: {reason, h_moved}` from its last stored frame. The failure row keeps `frames`; `orchestrator/ts.py` ~346-348. It is never gated, and omitted when absent.
- **Codes (RT-06).**
  - Add `identity_changed:(h_count_differs|h_not_single_parent|protected_h_moved|heavy_bonds_differ)` and `seed:identity_changed:…` to:
    - `_EXCLUSION_REASON` (`core/selectivity_models.py` ~39-44);
    - `CrestStartRefusal` (`conformers/ts_sampler.py` ~134; add `identity_changed`);
    - `SeedCheckDetail` (`core/enumeration_models.py`);
    - `review/schema/run_data.v1.schema.json`.
  - **Keep** `connectivity_changed`, `bond_changed:*` and `seed:bond_changed:ts` valid, so committed records validate and re-dump.
  - `review/bundle.py` ~453 keeps its "Dropped: bonds changed" count and adds the identity count.
- **Records (mission R4).** All are omitted while empty.
  - Fields: `identity_reason`, `h_moved`, `metal_contacts_formed`, `metal_contacts_lost` (each `[i, j, d_ref_A, d_found_A]`) and `h_move`.
  - They go on `SpeciesAudit`, `TSSampleAudit` and the seed identity record (readers: `core/{run_plan_models,selectivity_models}.py`, `orchestrator/{species,ts_ensemble,refine,scheduler,reporting}.py`, `review/export.py`).
  - `identity.csv` is written only when non-empty (`orchestrator/reporting.py`, the ADR-0093 `node_energies` pattern).
  - The RunData panel (`review/run_data.py`, `review/assets/eta-view.js`) shows metal contacts and moved H per structure.
- **Tests that read the old codes or the audit fields** (grep at `b438fcd`, 21 files):
  - `tests/e2e/{acceptance_record_v0100,acceptance_record_v070,loose_pucker_diagnostic,test_acceptance_record_v070,test_crest_stage,test_t4_flexible_helpers}.py`
  - `tests/unit/conformers/test_crest_wiring.py`
  - `tests/unit/core/{test_frame_fields,test_seed_check_models,test_selectivity_models}.py`
  - `tests/unit/orchestrator/{test_crest_ensemble,test_h_relabel,test_terminal_face_ensemble,test_ts_ensemble,test_ts_fallback,test_ts_fallback_seed_checks,test_ts_topology_record}.py`
  - `tests/unit/review/{test_dispositions,test_h_relabel_export}.py`
  - `tests/unit/test_dump_stability.py`, `tests/unit/test_identity.py`

  **Pre-ruled:** an assertion that a main-path sample or seed is excluded with `connectivity_changed`, `bond_changed:*` or `seed:bond_changed:ts` changes to the new `identity_changed:<reason>`. The seed-checks path keeps its old codes. Any assertion over committed records stays as is. List each changed assertion in the proof. **No byte pin moves in this slice.**
- **Pins (SR-4).** `test_dump_stability` re-dumps 74 `plan.json`, 27 `run_data.json`, 82 `scheduler_run.json` and 24 `summary.json` byte-equal. `test_plan_compat_v090` and `test_no_embedding_plan` compare fresh records with snapshots key for key, so a new field that appears at its default breaks them. That is a defect in this slice, not a re-pin. Also covered: the `assert_json_close` users.
- **Lore.** The identity ADR is registered PROPOSED at compile. The lead opens its approval row at this slice's audit PASS.
- **Ledger.** Node `eta_rxncat_topology_audit` (others touched: species_runner, selectivity, scheduler, reporting, core, conformers, review). `spec/compiled/architecture.yml` is not in `hacf_touches`. Run the updater once, after the commit.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative. SR-2: no engine; CPU suites go through the host line (`--ram-mb 4096`).

## 1. The Confidence Mandate

**Score: 9/10.**
- The rule is `same_chemistry` plus pair filtering. On the shipped outputs it gives exactly the verdicts the draft's Checklist 2 measured: 26 pass, 4 fail, all NHC TS5RR.
- Every reader was grepped at the base.

Residual: a fresh-run snapshot path that resolve did not list. The base-first pin run and the auditor's mutations catch it.

## Mini-requirements

1. `identity_check` implements mission R1 steps 1–7. Each reason, both exemptions (declared pairs, allowed moves), the RT-13 flown-off H, and `h_relabel` passing are unit-tested.
2. **Minima.** The Ru GFN2 int4atrans pattern is excluded with `identity_changed:h_count_differs`: a metal minimum, report policy, N75–H79 → Ru0 (fixture audit: Ru0–H79 1.485 Å, N75–H79 2.318 Å). A metal–heavy contact change in a minimum is recorded only.
3. **TSs.**
   - The main-path seed is checked against SI.
   - Ru TS_cis's Ru0–N25/C33/C40 contacts pass and are recorded.
   - NHC TS5RR's UMA geometry fails `h_count_differs` without the allowed move and passes with `[86, 69, 85]`.
   - CPA's breaking C0–C1 exemption works.
   - A failed search records `last_frame_identity`.
4. **Samples, the CREST start check and re-optimising refine** use the rule against SI. The M-1 metal-contact starts now pass.
5. Every new field and code is additive. Committed records re-dump byte-equal, and the old codes still validate.
6. CHANGELOG `## [Unreleased]` `### Added`/`### Changed`: the gate, the codes and the records. The identity ADR is PROPOSED; the release waits on TJ's approval.

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`. Run the pin tests **first**, at the base, and record them green.
- [x] `identity_check` with `IdentityVerdict`, then its unit tests (toy graphs + the three shipped patterns from fixture geometries, read by path, never from `tests/candidate_outputs/`).
- [x] Wire minima, the TS seed, samples, the CREST start check and refine; then the codes, regex, schema, records, `identity.csv` and the page panel.
- [x] Update the pre-ruled assertions and list them. CHANGELOG. Scrub. Suites through the host line. Commit. Run the updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change `perceive_bonds`, its cutoff, a window or a threshold (SR-6 of the draft; mission §6).
- **DO NOT** gate a metal–heavy contact or exempt a metal–H pair.
- **DO NOT** use the seed end point as the identity reference.
- **DO NOT** add the plan fields `breaking_bonds` / `allowed_h_moves` to `TSTemplateBinding` (slice 02).
- **DO NOT** rename or remove an old code. **DO NOT** let any committed plan, record or case dump change a byte.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [ ] The pin tests green at the base and after (counts 74/27/82/24; the snapshot tests).
- [ ] A unit test per reason, per exemption, for RT-13, and for `h_relabel`; the three shipped patterns (Ru int4atrans GFN2, Ru TS_cis contacts, NHC TS5RR with and without the move).
- [ ] Wiring tests: minimum, main-path seed vs SI, sample vs SI, CREST start vs SI, re-opt refine withheld, and `last_frame_identity`.
- [ ] Mutations (auditor, worktree): metal–H exemption added → a test fails; reference switched to the seed end → a test fails; the X–H gate under `report` removed → a test fails; a default-drop serializer removed → a pin fails.
- [ ] The pre-ruled assertion changes, listed. ruff check, the ruff format oracle, mypy, full pytest (counts, skips) and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R1–R6, the finding dispositions, the frozen-set table); ADR-0035, ADR-0047, ADR-0085, ADR-0094 (CANON).
- `orchestrator/{topology_audit,species,ts_ensemble,ts_fallback,refine,ts}.py`, `core/{selectivity_models,enumeration_models,run_plan_models}.py`, `conformers/ts_sampler.py`, `review/{run_data,bundle,export}.py`.

## Intent visual

N/A (non-visual slice; the page panel is a table of contacts and moved H).

## Status

- compiled

## Dependencies

- None. This is the first slice of the mission.
