---
mission: OPR.0.10.3
name: release-0.10.3
created: "2026-12-05"
---

# Notes - release-0.10.3

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-05 - mission scaffolded.
- 2026-12-05 - compile archive (`archive_specs.py`, for slice 05's design export, R21), hashed before the move:
  `spec/archive/20261205_022204_release_0_10_3/Draft_PRD.md` (sha256
  `f6633151ef814650432fc7a8d8cdd4e09380ad906a98d72173c12170f7884eca`, architect rev 1) and
  `spec/archive/20261205_022204_release_0_10_3/RedTeam_Report.md` (sha256
  `b329cab0ae6e4ca6007524907344ae22171197c2f8b09878d71b32efbc46211d`, red team rev 1). The rev 1 CONFLICTS file
  (`ca1a2cbe372ffd6b9e5671678b378805e79f007b2d338ba0bf2ec4e1472f42d5`) stays in the lead's planning drafts
  (`<planning>`), not archived.
- 2026-12-05 - compile: lore proposals ADR-0093 (node electronic energy; amends ADR-0075) and ADR-0094 (per-TS
  identity threshold at every level with the two-sided stop rule; Ru 0.35 and Pd breaking bonds; amends ADR-0035 and
  ADR-0047) registered PROPOSED; TJ approves with `/hyper-lore-approve`. **The v0.10.3 push waits on ADR-0094.**
- 2026-12-05 [measurement] (agent:hyper-resolve) H-5 / M-R4, before compile: `python3 <rig spec>/bin/hacf-host.py job
  run --job v0103-h5-tscis --rig eta-rxncat-hacf --ram-mb 7168 -- bash <slot>` (no `--gpu`; in-slot host check first,
  ok), slot `timeout --signal=ABRT --kill-after=30 2400 .venv/bin/eta-rxncat run <one-TS seeds-only TS_cis plan>`
  at `cbd0671`, `max_steps` 400. Job exit 0; run exit 0; wall 8:20 (10:10:22Z → 10:18:42Z); peak RSS 5,397,740 kB.
  **Converged in 161 steps**; ν −346.5 cm⁻¹; reaction overlap 0.519, highest non-reaction 0.206, KE 0.862; N75–H79
  kept. `scheduler_run.json` sha256 `461c0647e8c02cb9386893cc021754031fdaf6c593e932e21da1a1969bc5e307`. G-D N = 300.
  Scratch: `<home>/.cache/eta-rxncat-tmp/r0103/`.
- 2026-12-05 [measurement] (agent:hyper-resolve) M-R1/M-R2/M-R5: resolve's transcription equals the 12-02 inputs
  within 5e-9 Å; graph key `graph:04eb66afc835` on all three; automorphisms: eta's table 32 (heavy atoms, metal),
  H-included 1,719,926,784 (over the cap) on all three; every Ru plan seeds-only, so no compile block. Scratch:
  `<home>/.cache/eta-rxncat-tmp/resolve-0103/` and `r0103/`.
- 2026-12-05 - out of scope, carried by the lead: G-E (`breaking_bonds`, v0.10.4+); the metal bond rule (v0.10.4);
  heavy-atom-only relabelling for large non-metal graphs and the narrow sampled-ensemble path at
  `conformers/ts_sampler.py` ~683 (v0.11.0); the v0.10.4-precompile Draft_PRD rev 1 now hashes `7d09ceaa…0927`, not the
  `a41996dc…` the red team cited (re-read for §B, no change to this mission).
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.1) R1 count: committed-byte pins (test_dump_stability, V090_SHA256, V070_INDEX_SHA256) are safe, but test_plan_compat_v090.py (3 snapshots) and test_no_embedding_plan.py (4 snapshots) compare a FRESH run record/projection with a snapshot key for key, so any new GraphNodeResult field breaks them; a byte-pin scan must include assert_json_close users, not only hashed committed files. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.1) Lead ruling A on the slice 01 halt (2026-12-05 10:27Z): amend only test_plan_compat_v090.py and test_no_embedding_plan.py to check that E is on exactly the levels with G, pop it, then compare; pins and the 7 snapshots stay byte-equal; B and C rejected. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.1) TSEnsembleMember holds no E: node E for a TS is read from the lowest-G member's cached frequency row (refine.lowest_member_energy), so a test that fakes a TS run must also fake that read; slice 03/04 summaries now carry node_energies.csv beside the six CSVs. anchors: none

- 2026-12-05 11:52Z [deviation] slice OPR.0.10.3.2, lead ruling A: `review/export.py` changed outside the slice's
  `hacf_touches` (each template's overlap threshold passed into the options `_validation` builds, and the two new
  `TSIdentity` values filled), needed by H-2; byte-neutral at the default.
- 2026-12-05 11:53Z [deviation] slice OPR.0.10.3.2, lead ruling A: `orchestrator/refine.py` (the three member fields
  on a refined member) and `orchestrator/ts_fallback.py` (a per-template overlap threshold beside
  `forming_windows`) changed outside `hacf_touches`, needed by ADR-0094 item 5 and "every level"; byte-neutral at
  the default.
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.2) A new TS validation setting reaches records through four paths: run_ts_node and ts_job (scheduler), ts_fallback.py (candidate nodes), refine.py (builds its own TS members), and review/export.py (re-judges stored Hessians with options it rebuilds); a slice that lists only the scheduler path misses three. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.2) A default-drop on a model that no committed file dumps bare (TSValidation) is caught by no committed pin; mutate each new serializer separately and add a dump test where one survives. anchors: none

- 2026-12-05 13:24Z [deviation] slice OPR.0.10.3.3, lead ruling A: the records call the minimum `4atrans` and the
  case calls it `int4atrans`, so `tests/e2e/derive_case_pm.py` gained a default-off `--alias <record_id>=<case_id>`
  (unknown or colliding aliases are errors; the PM record states the map); the Ru command also passes its own
  `--projection` and `--solvation` arguments, which R9's command omits.
- 2026-12-05 13:25Z [deviation] slice OPR.0.10.3.3, lead ruling A: one Ru entry added to `CASE_DUMP_SHA256`
  (`test_case_dump_pins.py`, not listed in the slice). Consequence for slice 04: when R15 writes the person's
  confirmations into the Ru `case.yaml`, it moves this entry as well as `test_ru_case.py`'s pin of the unconfirmed
  state.
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.3) derive_case_pm.py falls back to the CPA --projection and --solvation names when they are omitted, and reads structure ids from the precompute records: at planning, check the record ids against the case ids and write both options into the command for every new case. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.3) Every new case.yaml needs one CASE_DUMP_SHA256 entry in test_case_dump_pins.py beside the plan pins in test_dump_stability.py; a data slice should list both. anchors: none

- 2026-12-05 [deviation] slice OPR.0.10.3.3 (recorded at slice 04 after its audit): `derive_case_pm.py` takes the
  PM1-only sign basis automatically for a sign entry with no converged PM2, a branch that runs only where the released
  tool raised `ValueError` (a window entry still refuses); a deviation in form, not in effect (slice 03 audit).
- 2026-12-05 15:22Z [deviation] slice OPR.0.10.3.4, lead ruling A (ruled addition): R15 moved a fourth file,
  `tests/unit/casestudy/test_ru_tutorial.py`: its toy case now sets L3d unconfirmed itself (it had inherited that from
  the committed `case.yaml`) and a stale docstring says "confirmed". No assertion changed.
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.4) A TS can pass imaginary-mode identity and gain new metal contacts: Ru TS_cis closed onto the ligand's N-aryl ring (Ru0-C33 2.91 to 2.18 A, three new perceived bonds). H-5 had the same end geometry but reported only the planned distances; read ts_review start_vs_end for every TS at planning, not only the named pairs. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.4) Confirming a case's literature rows turns its gates on in any fake-engine tutorial test that copies the committed case.yaml: a toy case must set every row's confirmation itself, and the R15-style slice should list that test. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.5) [deviation] Roadmap: slice 05 says renumber no Planned line; per the lead brief (under TJ "renumber or shift as you need") v0.10.4 is now structure identity + conformer ensembles and later lines move to .5-.10; the copied Martínez citation is identical at cbd0671 and 5f71c28 and Peschek stays off the Built line. docs/case-studies/POLICY.md "v0.10.2 to v0.10.6" and ADR-0094 "built in v0.10.6" (Pd) now carry old numbers; neither changed. anchors: none
- 2026-12-05 [field-note] (agent:hyper-execute, slice OPR.0.10.3.5) [field-note] A promoted release record pins a case.yaml by its file sha256 (ACCEPTANCE_RESULT and both case_comparison.json), so even a comment edit after the heavy run moves a pin: put final header comments in before the record run. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
