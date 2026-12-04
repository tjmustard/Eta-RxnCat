---
mission: OPR.0.10.1
name: release-0.10.1
created: "2026-12-03"
---

# Notes - release-0.10.1

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-03 - mission scaffolded.
- 2026-12-03 - compile archive (`archive_specs.py`, for slice 07's design export, R22):
  `spec/archive/20261202_191845_release_0_10_1/Draft_PRD.md` (sha256 `ce06a543…be98`) and
  `spec/archive/20261202_191845_release_0_10_1/RedTeam_Report.md` (sha256 `64d8dfd3…0657`).
- 2026-12-03 - compile: lore proposals ADR-0089 (literature-value policy) and ADR-0090 (case-study
  shape) registered PROPOSED; TJ approves with `/hyper-lore-approve`.
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.1) hypergraph_updater --from-diff <one rev> includes untracked files, so the untracked docs/ROADMAP.md marks eta_rxncat_scaffold dirty on every such run; the A..B form over the commit does not. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) Blocked before code: contracts lack a place for intermediate hartree values (unit enum, one formula per derivation), a link from a check row to the checked value, and delta_n for standard_state_shift. Start 9fa3b45. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.3) Seeds-only sampler returns the seed as its one sample and the ensemble does not search it again; review/export.py still re-validates with default thresholds, so a windowed TS would read out of window in the review bundle. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.3) A GFN2 level gates no forming distance (ADR-0047), so forming_window_angstrom changes no GFN2 verdict gate; the case GFN2 plan should not expect it to. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) casestudy imports orchestrator/reaction.py (owned by eta_rxncat_species_runner) for the standard-state shift; the node's compiled depends_on list does not name species_runner. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) A hypergraph_updater run for a later slice downgrades a node still dirty from an unaudited earlier slice to needs_review and overwrites provenance.last_slice (species_runner, slice 03 vs 02). anchors: none
- 2026-12-03 [measurement] (agent:hyper-resolve, slice OPR.0.10.1.4) PM2b landed (precompute runner, eta e946532, JOBS f1ca169c; records <home>/.cache/eta-rxncat-tmp/precompute-v010/20261203/v0.10.1-cpa-aza-cope-falcone2021/v0101-{uma,gfn2}-pm2b-*). Runner labels are 1-based (N8-H14 = SI 0-based N7-H13). UMA B-1 min: converged 37 steps, wall 55.5 s, VRAM 0.56 GB; bonds_formed/broken []; N7-H13 1.078->1.075, H13..O31 1.540->1.536; no mode below -20 (lowest 10.2). GFN2 B-1 min: converged 45 steps, wall 154.7 s; bonds_formed/broken []; N7-H13 1.078->1.116, H13..O31 1.540->1.423 (proton shifts toward O31 but no bond change). => T9: neither changes a bond, so topology_policy gate and K2 gated. UMA TS-1-minor P-RFO: converged 47 steps, 9 refreshes, search 221 s, wall 245 s, VRAM 0.55 GB; one mode below -50 (-226.7 cm-1); d(C5-C10) 1.784 A (below default 1.90, inside Q-V1 rec [1.55, 2.55]); breaking C0-C1 1.673. Full pipeline qRRHO 1 M (PM2 A-1, TS-1-major + PM2b): dG_dagger 26.86, ddG_dagger minor-major +2.08 (same sign as L1/L2), dG A->B -6.80 (RRHO -6.92). T11 for K2: basis [-9.10 PM1, -6.80 full] -> window [-10.6, -5.3]; L4' -11.029 lies OUTSIDE it (window is on eta's value per R8; flag for TJ at Phase 3). Slice 06 R18 timeout inputs: PM2/PM2b UMA walls A-1 55.7, TS-1-major 153.0, TS-1-minor 245.4, B-1 55.5 s. anchors: T9, T11, Q-V1, R18
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.4) Case data: transcription sha256 is of the quote's NFC UTF-8 bytes (mission R6); a case check does not compare the hash with the quote, so each case needs its own recompute test. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.4) Precompute records number atoms from 1; case files and PM.json use SI order from 0. Convert in one place and test it against the committed geometry. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.5) Slice 06: export_scheduler_run(case_comparison=) needs case_comparison.json plus title and licence_note; the tutorial block 5 builds it, so the E2E scratch dir already holds the bundle (bundle/) and tutorial_blocks.json (per-block walls). run_blocks has no timeout: wrap the pytest command. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.5) One RecordRun merges a node fallback templates, so per-template forming windows need RecordRun.validation_by_template; a lenient-reader twin drops pydantic aliases on required fields unless kept explicitly. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.6) On GFN2 the scheduler ends both CPA TS searches seed:ts_search_failed:no_reaction_mode, while the pre-build P-RFO from TS-1-major ran to its wall limit; a pre-build engine run did not predict the scheduler path. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.6) A pytest junit report names the machine (hostname attribute), which the publish scrub does not catch; replace it before committing candidates. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.6) Once a case gates a value as confirmed, comparing a harness plan alone marks the tutorial plan gated rows fail (plan_run_missing); give case compare both summaries. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.7) test_references scans the exported design docs, so run it again after the export: a DOI the draft names must be in README References. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.7) ensure-node --from-spec re-adds a spec/compiled/architecture.yml touch to the node files that slice 01 removed (TJ C2); reset with --files. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.7) At the v0.10.0 rebase, revisit test_identity roadmap_position (it says there is no v0.10.0), its 0.10.0 pin, the README Roadmap and CHANGELOG order. anchors: none
- 2026-12-04 - rebase onto released v0.10.0 (`fbf1462`): the commits were cherry-picked to
  `feature/eta-rxncat-v0.10.1-rebased`; `feature/eta-rxncat-v0.10.1` stays at `ad46e6e`. TJ chose to
  re-propose the two lore nodes, now ADR-0089 and ADR-0090. Lead rulings: the ledger gets structure
  only (the audit writes descriptions and inputs/outputs); a seeds-only search records
  `sampler_used: seeds_only`.

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
