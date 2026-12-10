---
mission: OPR.0.10.5
name: release-0.10.5
created: "2026-12-10"
---

# Notes - release-0.10.5

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-10 - mission scaffolded.
- 2026-12-10 - compile batch 2 (slices 06-07) done; spec/active archived by `archive_specs.py --label
  release-0.10.5`, sha256 checked before the move:
  - `spec/archive/20261209_220042_release_0_10_5/Draft_PRD.md` (sha256
    `35ef3343948f6e45859f9c0e8bc49c09ea71c35fa2f06b8299b22cb7507a805a`);
  - `spec/archive/20261209_220042_release_0_10_5/RedTeam_Report.md` (sha256
    `3b628032551d9bd0b5b72b8bcba17b8ffe639259d2aa672c34cd9069ffd69849`).
  - The planning copies (`<planning>/v0.10.5-charged/`) hold the same two files, byte-identical; slice 07's design
    export reads them, never `spec/archive/`.
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.1) import eta_rxncat.conformers.generate as m binds the package function generate, not the module; monkeypatch through importlib.import_module("eta_rxncat.conformers.generate"). anchors: none
- 2026-12-10 [field-note] (agent:hyper-execute, slice OPR.0.10.5.1) The updater stale hook marked the five PROPOSED v0.10.5 ADRs (0102-0106) stale on slice 01 diff; refine.applies cannot be imported by run_plan (refine imports run_plan), so the node-level rule is restated there. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
