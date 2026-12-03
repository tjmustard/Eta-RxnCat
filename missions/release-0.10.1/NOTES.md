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
- 2026-12-03 - compile: lore proposals ADR-0078 (literature-value policy) and ADR-0079 (case-study
  shape) registered PROPOSED; TJ approves with `/hyper-lore-approve`.
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.1) hypergraph_updater --from-diff <one rev> includes untracked files, so the untracked docs/ROADMAP.md marks eta_rxncat_scaffold dirty on every such run; the A..B form over the commit does not. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) Blocked before code: contracts lack a place for intermediate hartree values (unit enum, one formula per derivation), a link from a check row to the checked value, and delta_n for standard_state_shift. Start 9fa3b45. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.3) Seeds-only sampler returns the seed as its one sample and the ensemble does not search it again; review/export.py still re-validates with default thresholds, so a windowed TS would read out of window in the review bundle. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.3) A GFN2 level gates no forming distance (ADR-0047), so forming_window_angstrom changes no GFN2 verdict gate; the case GFN2 plan should not expect it to. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) casestudy imports orchestrator/reaction.py (owned by eta_rxncat_species_runner) for the standard-state shift; the node's compiled depends_on list does not name species_runner. anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.1.2) A hypergraph_updater run for a later slice downgrades a node still dirty from an unaudited earlier slice to needs_review and overwrites provenance.last_slice (species_runner, slice 03 vs 02). anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
