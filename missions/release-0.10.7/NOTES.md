---
mission: OPR.0.10.7
name: release-0.10.7
created: "2026-12-20"
---

# Notes - release-0.10.7

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-20 - mission scaffolded.
- 2026-12-20 - compiled in parts: slices 01 and 02 now, 03 to 12 held. `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` exits 1 at this compile, with this output:

  ```
  mission: missions/release-0.10.7
  US1: 01-candidates-out, 02-cpa-external-si
  US2: (no slice)
  US3: 01-candidates-out, 02-cpa-external-si
  US4: 02-cpa-external-si
  US5: (no slice)
  US6: 02-cpa-external-si
  US7: (no slice)
  US8: (no slice)
  uncovered stories: US2, US5, US7, US8
  fix the lines above
  ```

  The lead's ruling (2026-12-20 06:00Z): a deviation from hyper-resolve Step 3b for this staged compile only. US2, US5, US7 and US8 belong to the held slices 03 to 06. The check must exit 0 once slices 03 to 06 are compiled, and the batch that brings in 06 doesn't hand back without that.
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.1) PROMOTED_FILES in acceptance_record_v040.py is read by check(), not only by merge; removing the v0.3.0 candidates left ADR-0027 with an anchor that matches no path. anchors: none
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.2) Break scripts that allocate near the job's reservation: one process per job or reserve the sum (two at once peaked 4555 MB over 4096 and the rig ran alone for 7 days). anchors: none
- 2026-12-20 [field-note] (agent:hyper-execute, slice OPR.0.10.7.2) pytest -rs gives file:line, not ids; for a proof list of new skips, collect with a plugin that reads the skipif marks (no test runs). anchors: none
- 2026-12-21 (resolve) Batch 2 compiled: slices 03, 04 and 05, and ADR-0112 proposed with 03 (TJ approves it before 04 is built). `hyper_stories.py --mission missions/release-0.10.7 --require` exits 1 with "uncovered stories: US7, US8"; both belong to slice 06, still held. Under the lead's ruling of 2026-12-20 06:00Z, the batch that brings in 06 doesn't hand back until it exits 0.
- 2026-12-21 (resolve) Batch 3 compiled: slices 06 to 10. `hyper_stories.py --mission missions/release-0.10.7 --require` exits 0, "every story is covered"; the deviation of 2026-12-20 is closed. The never-run modules that slices 07 to 09 name come from a collection-only run at 529e666: 40 modules have every test deselected by default, and 27 of them name a Liu or Cheong input. Slices 11 and 12 stay held.

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
