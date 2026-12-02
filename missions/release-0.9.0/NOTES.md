---
mission: OPR.0.9.0
name: release-0.9.0
created: "2026-12-01"
---

# Notes - release-0.9.0

Context and observations that help the mission but do not change its `SPEC.md` contract or its
`PROGRESS.md` acceptance checklist belong here. `hyper_lore.py note --mission <dir>` appends them.

## Notes

- 2026-12-01 - mission scaffolded.
- 2026-12-01 [field-note] (agent:hyper-execute, slice OPR.0.9.0.1) ADR-0074 says the perceiver runs covFactor 1.3, but mapping.report.perceive_bonds runs RDKit DetermineConnectivity with its defaults (useVdw=False): atoms are bonded closer than the covalent-radius sum + 0.45 A, a hydrogen takes one bond (its nearest), and covFactor is inert (unchanged at 1.0 and 2.0; Pd-P cutoff 2.91 A, not 3.20 A). Behaviour is unchanged; the PROPOSED text should read the real rule (DV-14, slice 01 probe). anchors: ADR-0074
- 2026-12-01 [field-note] (agent:hyper-execute, slice OPR.0.9.0.1) M1 on raw seed XYZ files shows 37 spurious diffs: the files are not in AddHs order, so a hydrogen index sits on another carbon. Pool members and plan templates are in SMILES order (the pipeline reorders seeds with generate._check_seed); measured in that order all 83 minima match their SMILES graph and all 49 TS geometries match the reactants' graph once forming bonds are set aside. anchors: none
- 2026-12-01 [field-note] (agent:hyper-execute, slice OPR.0.9.0.1) topology_changed:<kind> is not in scheduler.SPECIES_REASONS, so _classify reads it as a host fault: a species node whose every conformer changed topology stops (stopped:topology_changed:<kind>) instead of falling through to the next template. Adding the four codes to the table (template fault) would fall through; the mission names no class, so it was left to the lead. anchors: none
- 2026-12-01 [field-note] (agent:hyper-execute, slice OPR.0.9.0.3) SchedulerRun.selectivity.signed_ddG_dagger_kcal_mol is a mapping, so selectivity.csv writes it as sorted key=value pairs joined by semicolons; the ledger file is on five nodes so every updater run dirties scaffold, store, hw_probe and core. anchors: none
- 2026-12-02 [field-note] (agent:hyper-execute, slice OPR.0.9.0.4) The mode table maps the lowest conformer to its frequency row by kept-row order (no frequency key is recorded per member); it falls back to the first kept row and says so when counts differ. Adding a frequency_key to ConformerMemberRecord would make it exact. anchors: none
- 2026-12-02 [field-note] (agent:hyper-execute, slice OPR.0.9.0.8) Slice 08: an existing thermo test used a C-N forming bond to exercise the GLOBAL window; C-N now takes the table, so it moved to an H-N bond. The ensure-node merge appended src/eta_rxncat/thermo/ts.py to eta_rxncat_thermo files though the thermo glob already covers it. anchors: none

## Lore capture

- replans: <filled by the lead at mission close>
- stories: <STORY ids proposed by the scribe, or none>
