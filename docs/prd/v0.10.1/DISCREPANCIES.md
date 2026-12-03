# v0.10.1 discrepancy register

The differences between the draft plan for v0.10.1 and the code or the data, from mission
`missions/release-0.10.1/SPEC.md` §5 "Discrepancies". R- and T-numbers cite that SPEC.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. An audit lists a
row in its PASS handoff when its slice satisfies it, and the scribe closes it at v0.10.1 docs time.

| Id | Draft or plan | Real code or data | Resolution | Slice | Status |
|---|---|---|---|---|---|
| DV-01 | A selector over a `steps` table; ΔG‡ and ΔG_r "in summary.json" | The tables are `nodes`, `cycles`, `selectivity`, `topology` and `candidates` (`orchestrator/reporting.py`) | The `node_difference` selector over the `nodes` rows | 02 | resolved (slice 02) |
| DV-02 | ΔE rows are compared | Neither `summary.json` nor `SchedulerRun` holds an electronic energy | The ΔE rows (L9, L10) are literature-only; the tutorial shows the measured ΔE beside them | 04, 05 | resolved (slices 04, 05) |
| DV-03 | "plans set v0.8.0's stall budget and cap" | There is no `RunPlan` field; they are module constants (`_geometric_worker.py`) | The sentence is dropped | 04 | resolved (slice 04) |
| DV-04 | `topology_policy: report` "for the node" | `RunPlan.topology_policy` is plan-wide | Mission T9 sets it for the whole plan | 04 | resolved (slice 04) |
| DV-05 | Constants "from `eta_rxncat.thermo`" | `HARTREE_KCAL_MOL` is in `engines/units.py` | R7 cites that module; `casestudy` imports it from there | 02 | resolved (slice 02) |
| DV-06 | One SI page per structure (S74, S139, S206, S335) | The records span S74–S76, S138–S141, S206–S208 and S335–S337 | The mission's case pins give the ranges | 04 | resolved (slice 04) |
| DV-07 | "63 TS conformers" | The article reports 31 + 32 located transition states; the SI holds 9 + 8 full-system TS-1 records | `SOURCES.md` states both counts | 04 | resolved (slice 04) |
| DV-08 | A `no_intact_member` outcome | Not in `src`; an all-excluded species raises `SpeciesEnsembleEmptyError` and stops the node | Mission T9 | 04 | resolved (slice 04) |
| DV-09 | The C–C forming window | The default is [1.90, 2.90] Å; the case transition states are 1.73–1.81 Å | A per-TS-node window in the plan (Q-V1, R24) | 03, 04 | resolved (slices 03, 04) |
