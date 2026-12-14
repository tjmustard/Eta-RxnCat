eta v0.9.0 adds a covalent topology audit (mission release-0.9.0, R1-R8, R29; red team C-1, H-3, H-4, M-2, M-3).

- One perceiver: `mapping.report.perceive_bonds` (RDKit DetermineConnectivity defaults, covFactor 1.3). No radii table, no second perceiver, the factor is never tuned in a slice (a spurious diff is stop-and-report).
- Minima: each species member is audited against its declared SMILES graph (RDKit AddHs, pool atom order) right after optimize and again after each imaginary-mode push, before dedup and the energy window. Under `topology_policy: gate` (the default) a changed member is dropped as `topology_changed:<kind>`; `report` keeps it. Survivors are weighted by the unchanged ensemble code.
- TS samples and refined TSs are recorded only (ADR-0035): reference = the sample's seed graph, allowed changes = forming bonds, a change touching an active atom is `active_*`. No TS gate, code or result changes.
- Compatibility: the new plan fields (`topology_policy`, `spectator_rings`) are dropped from the plan dump at their defaults, so every existing `plan_sha256` is unchanged; `SchedulerRun.topology_audits` is omitted when empty and kept out of `result_projection`.
