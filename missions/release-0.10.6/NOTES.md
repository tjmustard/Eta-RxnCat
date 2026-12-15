---
mission: OPR.0.10.6
name: release-0.10.6
created: "2026-12-13"
---

# Notes - release-0.10.6

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-13 - mission scaffolded.
- 2026-12-13 [field-note] (agent:hyper-resolve, slice OPR.0.10.6) Near a metal, eta perceives an eta2-H2 ligand as two M-H bonds and never as H-H, even with the H-H distance compressed to 0.70 A (red team, 12-04, Faiges 2021 Ir TSs). Judge it by the H-H distance, not by the bond graph. anchors: eta_rxncat_mapping
- 2026-12-13 [field-note] (agent:hyper-resolve, slice OPR.0.10.6) The next mode's signed overlap is not the highest competing overlap. On the three Ir TSs found on UMA (12-12) the next mode is at 0.030 or less, but another real mode reaches 0.385 to 0.406. Read max_non_reaction_signed_overlap when setting a per-TS threshold (ADR-0094 item 2). anchors: eta_rxncat_thermo, ADR-0094
- 2026-12-13 [lead-ruling] (agent:hyper-execute, slice OPR.0.10.6.1) Lead ruling 12-13 (A): freeze_core_only.core_only in tests/unit/orchestrator/test_scheduler.py may take the sixth argument (breaking bonds) and ignore it; no pin, value or assertion changes. Reason: a third fixed-signature double of frozen_atoms, beyond the two the SPEC names. It failed test_a_run_whose_embedding_succeeds_is_byte_equal_to_the_start_sha[default, fallback] and test_the_projection_is_byte_equal_to_the_base[default, fall_through, two_levels] in both suite forks. A scratch probe with the new signature gave 46 passed, so the pins hold. anchors: eta_rxncat_scheduler
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.1) A new argument on frozen_atoms or forming_bond_configuration breaks fixed-signature test doubles; test_scheduler.freeze_core_only is imported by test_plan_compat_v090 and test_no_embedding_plan, so a targeted run that skips these three files misses it. anchors: eta_rxncat_scheduler
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.2) Non-finite coordinates reach pair_rmsd and raise numpy LinAlgError, not PairingError, so compare does not count them as refused; unchanged by this slice (_skips returns false for them as before). anchors: none
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.2) A pairing of a structure with equal principal moments (SF6) takes about 1.7 s a pair (the grid of turns), so property tests on spherical shapes need few pairs. anchors: none
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.2) Replaying a detached worktree while code changes: slot scripts assert the worktree sha and path; chain the after run behind the before run in one worktree. anchors: none
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.2) CHECKPOINT (context cap). Base 18a65a4, Start 92206ae, code commit 9d32e12. DONE: all tasks; both replays (0 gate failures); full suite both numpy (5920p/1s, 5917p/4s, exit 0); ruff, format, mypy, scrub 0; ensure-node (no change); updater once (do NOT rerun; it marked ADR-0108 and ADR-0109 stale); progress executed; proof/01-builder.md, PROOF.md, boxes ticked; scrub with all staged 0 violations. NEXT: (1) the proof commit only: it failed once, exit 128, git index lock already present (not removed by me); files are staged by name (v0.10.6 report md+json, lore map and graph, mission NOTES+PROGRESS, slice PROGRESS/PROOF/SPEC/proof, architecture.yml); add this NOTES.md line too; message file: s0106-2/commit-proof.txt in the eta cache dir. (2) hand the claimed row to the lead with tags mission:release-0.10.6,slice:OPR.0.10.6.2, body from proof/01-builder.md; deviations for the auditor: floor tests renamed to bound, 24 spherical property pairs, CPA smoke step in the replay slot. (3) remove the s0106-2 scratch once the audit no longer needs it. anchors: none
- 2026-12-13 - compile session 3 (slices 03 to 05) done; spec/active archived by `archive_specs.py --label release-0.10.6`,
  hashed before the move:
  - `spec/archive/20261213_102227_release_0_10_6/Draft_PRD.md` (sha256
    `7d2cbb97c9206a39b6c4a7a03ebeec3cce46e6805f511cf636d29ba4a9453c67`);
  - `spec/archive/20261213_102227_release_0_10_6/RedTeam_Report.md` (sha256
    `a7b88dcc999a6c9dde580bf46c0f6d7357943e615e9088bc3bd40ab1a2a72fe2`).
  - The same two files, with the same sha256s, are in `<planning>/` (the lead's folder `drafts/v0.10.6-ir/`). Slice 05's
    design export reads them there, never `spec/archive/`. Slice 03's inputs are in `<planning>/slice03-inputs/`.
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.3) The Faiges 2021 SI prints its energies only in the header lines of its plain-text geometry file; its document file and the article print none. anchors: none
- 2026-12-13 [field-note] (agent:hyper-execute, slice OPR.0.10.6.3) A new shipped plan needs a row in three pin tables: CASE_DUMP_SHA256, a PLAN_SHA256_V* dict inside LATER_PLAN_SHA256, and PINS in test_shipped_plan_keys_v0106.py. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.7) Every DOI cited in a case's SOURCES.md must also be in README References (test_references.py), including SI-record DOIs like .s001; plan the README line with the SOURCES.md edit. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.8) A same-size in-place mutation (1.17 back to 1.15) rewritten within one second reuses the stale .pyc: run mutation loops with PYTHONDONTWRITEBYTECODE=1 and print the imported value per run. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.6) ensure-node put tests/e2e/build_case_graph.py on eta_rxncat_species_runner although the SPEC places the builder with eta_rxncat_scaffold; no node owned it before. A host job can wait 45 minutes while the rig runs alone: submit with --wait-s and retry on 75 and 3. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.4) A pytest --basetemp holds both <test>0 and a <test>current symlink: a glob over basetemp/*/ matches twice; name the numbered dir. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.5) A derived number (our subtraction of two SI energies) was once written as the paper's value and only the slice 03 audit caught it: state whose number it is and its class (printed or derived) wherever a comparison value is first written, not at the verdict. anchors: none
- 2026-12-14 [field-note] (agent:hyper-execute, slice OPR.0.10.6.9) The graft RMSD tolerance is keyed on metadata.alignment_rmsd_angstrom only; a 3 ULP move reproduces GitHub's value exactly (...216), and +-2e-9 fails all 12 tests on the RMSD, so no second float rides on it. anchors: none
- 2026-12-15 [field-note] (agent:hyper-execute, slice OPR.0.10.6.10) A withdrawn-file guard needs its own list name: tests/withdrawn.sha256 reads like si.sha256, but si.sha256 also resolves the shipped plans files in e2e5/xyz, so the removed paths cannot live there. Run a suite job with TMPDIR exported in the job script itself; an unset TMPDIR fills the /tmp quota and fails hundreds of tests. anchors: none

## Lore capture

- replans: 5
- stories: STORY-0008, STORY-0009, STORY-0010, STORY-0011, STORY-0012
