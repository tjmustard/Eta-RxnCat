---
mission: OPR.0.10.0
name: release-0.10.0
created: "2026-12-03"
---

# Notes - release-0.10.0

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-03 - mission scaffolded.
- 2026-12-03 - compile inputs archived by `archive_specs.py --label release-0.10.0` (sha256 taken
  before the move):
  - `spec/archive/20261203_084242_release_0_10_0/Draft_PRD.md` (from Draft_PRD rev 1)
    `e8a50a6e3b453541f1384c689137b7fde571f4e883b38b25b60eca5605d442e4`
  - `spec/archive/20261203_084242_release_0_10_0/RedTeam_Report.md`
    `a8c104596847522764d99089e62bd7a29b83637849896490cccfb33c85e04992`
  - `spec/archive/20261203_084242_release_0_10_0/RedTeam_Report_rev1.md`
    `0fb950ea552d4598161281c4dab3f9103580652caa5c044bb8cb8c71134cffa6`
  The archive was written in the compile worktree; slice 07's design export (R21) reads these paths,
  so the lead places the directory in the main checkout's `spec/archive/`. The same bytes are also in
  the pre-compile drafts directory.
- 2026-12-03 - lore proposed at compile: ADR-0078 … ADR-0084 (mission SPEC "PROPOSED lore" items 1–7).
- 2026-12-03 - TJ Q-T1b A folded in at compile (R5a, T14, ADR-0084): the `diene_v1` supplement
  restores Tier 1's s-cis gate. PM10 scripts and outputs stay in resolve's scratch, outside the repo.
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.1) openconf has no __version__ (use importlib.metadata); max_out only cuts its final selection, and it seeds random and numpy.random globally anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.1) Cu TS pose search yields 7 samples only with preset transition_metal at 100 kcal/mol (1 with ensemble/analogue); relevant to slice 03 PM1 and slice 04 PM5 anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.2) openconf finds both mirror conformers that a small ETKDG pool can miss (n-butane: anti, g+, g-), so tests that count records or engine calls on a small pool must say sampler: etkdg; openconf ignores n_embed. anchors: tests/unit/orchestrator/orchestrator_helpers.py
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.3) An openconf TS sample can re-converge onto the seed saddle and absorb the seed in the lowest-G merge (the seed index is then no member), or give nothing distinct; tests that need a separate sample must say sampler: etkdg. anchors: tests/integration/test_seams_ts_gfn2.py anchors: none
- 2026-12-03 [field-note] (agent:hyper-execute, slice OPR.0.10.0.8) Accepting a structure by relabelled H is not local to the gate that admits it: every later face, RMSD or merge on the stored (unpermuted) geometry, refine.py included, must apply the recorded pairs first, or the refined node fails face_mismatch or sums one shape twice. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
