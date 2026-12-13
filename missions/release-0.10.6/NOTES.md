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

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
