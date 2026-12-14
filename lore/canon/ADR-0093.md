## Context

TJ chose Q-F2 B ("Both ddG and ddE") on 2026-12-01 and, on 2026-12-04, Q-F4 B: build the electronic energy
into `summary.json` so a gas ΔΔE‡ can gate (v0.10.3, the Ru case: L2, the M06-D3 single-point ΔΔE‡ 10.777).
Up to v0.10.2 a run's summary holds only G: `GraphNodeResult.g_hartree_by_level` (`core/run_plan_models.py`),
the `nodes` table of `orchestrator/reporting.py`, and `casestudy/compare.py` `_node_energy`, which reads
`g_hartree` only. Each member's `ThermoResult.electronic_energy_hartree` exists in the run store.

## Decision

1. A node's electronic energy per level, `GraphNodeResult.e_hartree_by_level`, is **the electronic energy of
   the member with the lowest G at that level** (summed with the item counts, as G is), ties broken by the
   lowest member index. It is omitted from the dump while empty, so every committed run record re-dumps
   byte-equal.
2. This is a different object from the node's G, which is the ensemble G (`orchestrator/refine.py`). For a
   one-member node (every seeds-only case) the two describe the same structure; for a multi-member node they
   do not, and a ΔE then compares lowest-G members while a ΔG compares ensembles. A unit test with a
   two-member node shows the difference.
3. The summary gains a separate `node_energies` table (`node_id`, `level_id`, `e_hartree`), written only when
   non-empty. The `nodes` table and `nodes.csv` stay byte-equal. This amends ADR-0075's fixed table list
   (five CSV tables become five plus an optional sixth).
4. `NodeDifference.energy: g | e` (default `g`, dropped from the dump at its default) lets a case compare ΔE.
   The released CPA and NHC `case.yaml` dumps stay byte-equal.
5. The review export (`review/run_data.py`, `review/export.py`) stays G-only.
6. A refinement level's E is the single point's electronic energy of that same lowest-G member; it is
   reported, never gated (ADR-0047).
7. Each case decides its ΔE rows at planning. The CPA and NHC ΔE rows stay report-only (TJ: "Keep them
   report-only (Rec)").

## Consequences

Every new `scheduler_run.json` gains a field; old records and summaries re-derive byte-equal
(`tests/unit/test_dump_stability.py`). Future re-runs of committed cases show the new table in
candidate-vs-fixture deltas, an additive change the CHANGELOG states.
