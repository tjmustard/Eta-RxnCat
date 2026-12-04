---
id: OPR.0.10.0.13
slice: 13-ts-topology-seed-only
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Apply TJ's replan 7 rule to the Tier 3/4 TS topology row (every existing ts_sample audit allows exactly the forming bonds and at least one exists; a seed-only TS node is reported by name, not failed) with a reported seed_only_nodes companion, tests and mutation pins, then re-judge all ten tier x engine runs offline, regenerate the acceptance record and hand the changed candidate files to the operator."
depends_on: [OPR.0.10.0.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: [tests/e2e/five_tier.py, tests/e2e/acceptance_record_v0100.py, "tests/unit/**", "tests/candidate_outputs/v0.10.0/**", "docs/prd/v0.10.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0027, ADR-0047]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: TS topology row over existing audits, seed-only TSs reported

## Intent

Apply TJ's replan 7 ruling to the five-tier row `ts_topology_records_allowed_forming` (Tiers 3 and 4).
The row passes when every existing `ts_sample` topology audit of the tier × engine allows exactly its
template's forming bonds and at least one such audit exists. A TS node with no sample beyond its seed
is reported by name, not failed. Then re-judge all ten tier × engine runs of slices 05 and 06 offline
from their kept run files, regenerate `ACCEPTANCE_RESULT.json`, and hand the changed candidate files to
the operator (mission R35, T34, G11; TJ Topology-R7).

Context the builder needs:
- **Why (slice 06's residue).** On GFN2, openconf generated no sample beyond the seed pose for
  TS1a_n (Tiers 3 and 4), so no sample was searched and no `ts_sample` audit was written
  (`orchestrator/ts_ensemble.py` appends an audit only for a searched sample whose search returned a
  record, ≈ line 701). `obs_ts_topology` (`tests/e2e/five_tier.py:1251`) returns `False` for a TS node
  with no audit, so t3.gfn2 and t4.gfn2 went pass → fail on this row alone. Every existing audit
  matched the forming bonds. Under R16 that was a finding for TJ; TJ has now ruled.
- **Order.** Built after slice 06 is audited and before slice 10 (mission order: 06 → **13** → 10 →
  11 → 12 → TJ Phase 3 → 07). Offline: no engine runs and no host-queue job.
- **Slice 06's files are not edited.** This slice's Phase 3 block goes to the lead in its hand-back,
  to be appended to slice 06's Phase 3 row, the same way slice 12's CREST blocks are (R32).

### The rule (requirement 1)

`obs_ts_topology(ev)` over every run of the evidence (one tier × engine; Tier 4 has two commands):
- For each TS node of each run, collect its `ts_sample` audits. If any audit's allowed changes differ
  from its template's forming bonds (sorted pairs, as now) → `False`. Each matching audit counts
  towards `checked`.
- A node with **no** audit is **seed-only** iff the run has at least one `TSUnitRecord` for that node
  with `ensemble is not None` and every such unit's `samples` hold only the seed (`index == 0`,
  `source == "seed"`). A seed-only node is collected for the report and does not fail the row.
- A node with no audit that is **not** seed-only still fails the row, as in v0.9.0. That covers a
  node whose seed failed (`ensemble is None`; the existing test at
  `tests/unit/test_five_tier_harness.py` ≈ line 1475 stays green unchanged) and a node that drew
  samples none of which returned a record. TJ's ruling covers nodes with no samples; anything else
  stays a finding.
- Return `checked > 0`: at least one audit in the tier × engine (all its commands together, as now).

The row id, target, op (`==`), bound (`True`), scope, kind and source text stay as v0.9.0 defines
them. Keep the classification in one pure helper (`ts_topology_scan(ev)` returning the matched count,
the first mismatch if any, and the seed-only nodes per run), used by both observers, so the gate and
the report cannot disagree.

### The reported companion (requirement 2)

A new row in Tier 3 and Tier 4, after `ts_topology_records_allowed_forming`:
`<tier>.ts_topology_seed_only_nodes`, target `ts.seed_only_nodes`, op `report`, bound `None`, unit
`count`, kind `physics`, source `"TJ replan 7: a TS node with no sample record is reported, not failed"`.
Its value is a mapping from run label to the sorted seed-only node ids, with only the runs that have
any, so `{}` when none. The Phase 3 page renders each entry as `"<node>: seed only, no sample record"`.
It is never gated, under `evaluate_row`'s existing `report` path.

### Tests and pins (requirement 3)

In `tests/unit/test_five_tier_harness.py`, using the golden-record builder: add a tweak that turns a
named node seed-only (its units' `samples` = the seed only, its audits removed).
- (a) Every audit matches → pass; the companion reports `{}`.
- (b) One audit's allowed changes differ → fail.
- (c) One node is seed-only and every other audit matches → pass, and the companion names that node
  under its run label.
- (d) Every TS node of the tier × engine is seed-only, so there are no audits at all → fail; the
  companion still names them.
- (e) A node with no audit whose units drew a non-seed sample → fail.
- (f) The existing seed-failure test (`ensemble is None`) → fail, unchanged.

Mutation pins, each run in a worktree on the changed source and recorded in the proof as caught:
- M1: drop the `checked > 0` return (always `True` at the end) → (d) fails.
- M2: treat every audit-less node as seed-only → (e) and (f) fail.
- M3: skip the forming comparison → (b) fails.
- M4: the companion reads a different list from the gate (bypass the shared helper) → (c) fails.

`ROW_FUNCTION_DIGESTS["obs_ts_topology"]` (the v0.9.0 slice 10 digest pin) is a deliberate change:
replace the digest with the new source's, and add `ts_topology_scan` to the pinned set with a note
naming TJ's replan 7 ruling. `test_the_table_renders` and the Tier 3/4 row tests must name the new row.

### The offline re-judge (requirement 4)

- **Inputs.** Copy the latest scratch acceptance root (slice 06's accroot, which carries slices 05 and
  09) to `<tmp>/s13-run/accroot`; slices 09 and 12 use the same chain. It holds the ten tier × engine
  run directories (`runs/<label>/{plan,scheduler_run,command}.json`, plus Tier 1's supplement file).
  Before re-judging, match every `assertions.json`, `tier_delta.json` and run file by sha256 against
  the candidates' MANIFEST lines (by sha only, never reading `tests/candidate_outputs/`). Then
  reproduce the current `ACCEPTANCE_RESULT.json` byte-equal from the untouched copy. A sha mismatch,
  or an accroot that is missing or incomplete, is stop-and-report to the lead.
- **How.** Re-judge in a second copy, because `assemble` rewrites `summary/` and `walls.json`. Add a
  small offline entry point in `five_tier.py`, `rejudge(out, tier, engine)`: `assemble` → `evaluate`
  → `write_assertions` → `write_tier_delta`. No `run_plan`, no engine, no store. Keep the re-judged
  accroot: slice 12 copies it next.
- **Expected.** t3.gfn2 and t4.gfn2: the row goes fail → pass, and the companion names TS1a_n (plus
  any other seed-only node). t3.uma and t4.uma: every row status unchanged, and the companion is added
  (`{}` or names). t1, t2 and t5 (both engines): `assertions.json` and `tier_delta.json` are
  **byte-equal** to the kept ones; any difference is stop-and-report. Every other t3/t4 row status
  unchanged; any other change is stop-and-report.
- **Acceptance record.** Regenerate `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` with
  `tests/e2e/acceptance_record_v0100.py` from the re-judged scratch root, fail-closed as before.
  Extend the generator only if it refuses the new reported row; any such change has its own test.
  Its diff shows only the t3/t4 tier blocks and tier deltas moving (and their source shas).
- **Candidate sets.** The four t3/t4 sets change (`assertions.json`, `tier_delta.json`, and the
  re-assembled `summary/` and `walls.json` only if they differ by bytes; list each). Their replacement
  goes through the **operator**: copy commands, a sha256 MANIFEST and the commit message in the
  hand-back (ADR-0027; slices 05, 09 and 12 precedent). The acceptance record commit follows the
  operator's.

### The Phase 3 block (requirement 5)

A block for slice 06's Phase 3 row, in the hand-back: TJ's rule quoted; the t3/t4 statuses before and
after per engine; the seed-only nodes per tier × engine and run, rendered as
`"<node>: seed only, no sample record"`; and a pointer to the companion row in the re-judged sets.

## 1. The Confidence Mandate

**Score: 9/10.**
- The seam is one observer and its row table, both read at `8eb39c6`: `obs_ts_topology`
  (`five_tier.py:1251`), `_t3_rows`/`_t4_rows` (`:589`, `:643`), `evaluate_row`'s report path
  (`:1579`), and `TSUnitRecord.samples` with `index`/`source` (`core/run_plan_models.py:583`, `:657`).
- The audit-write condition was read at `ts_ensemble.py` ≈ 701, so "seed-only" is derived from the
  record and is not assumed.
- Residual: the exact scratch paths of slices 05 and 06 are named in their proofs, and slice 06's
  proof lands with its hand-back.

## Mini-requirements

1. `obs_ts_topology` implements TJ's rule through the shared `ts_topology_scan`. The row id, op,
   bound and source are unchanged.
2. `<tier>.ts_topology_seed_only_nodes` is reported in Tiers 3 and 4, from the same scan.
3. Tests (a)–(f) are green; pins M1–M4 are caught in a worktree; the digest pin is updated and
   explained.
4. All ten runs are re-judged offline, with t1/t2/t5 byte-equal, t3/t4 changed only as expected, and
   `ACCEPTANCE_RESULT.json` regenerated by the generator.
5. The changed candidate files go to the operator with copy commands, a MANIFEST and a message. The
   Phase 3 block goes to the lead.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index`; confirm slice 06 is audited.
- [x] `ts_topology_scan`, the new `obs_ts_topology`, `ts.seed_only_nodes`, the two rows.
- [x] The tweak, tests (a)–(f), the digest pin, mutation pins M1–M4 in a worktree.
- [x] `rejudge`; scratch copies sha-matched; ten re-judges; byte and status comparisons.
- [x] Regenerate `ACCEPTANCE_RESULT.json`; operator hand-off for the candidate files.
- [x] Five oracles; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change the row's id, op, bound, scope or source, or any other row's gate.
- **DO NOT** report a node whose seed failed, or a node that drew samples, as seed-only.
- **DO NOT** run an engine, `run_plan`, or a host-queue job; this slice is offline.
- **DO NOT** read or write `tests/candidate_outputs/`; the operator commits the candidate files.
- **DO NOT** edit slice 06's files; the Phase 3 block goes to the lead.
- **DO NOT** read `spec/archive/`, or open Eta_Scripts or nMap.

## Proof contract

- [x] The diff of `obs_ts_topology`, `ts_topology_scan` and the rows (requirements 1, 2).
- [x] Test names and results for (a)–(f); M1–M4, each with its worktree command, caught; the old and
      new digests (requirement 3).
- [x] Per tier × engine: input shas against the MANIFEST, row statuses before and after, the companion's
      value, byte-equality for t1/t2/t5 (requirement 4).
- [x] The generator command and exit, and the `ACCEPTANCE_RESULT.json` diff summary (requirement 4).
- [x] The operator's copy commands, the MANIFEST, and the operator's commit verified by sha256 when it
      lands; the Phase 3 block (requirement 5).

## Source material

- Mission §5 R16, R18, R35, T34; TJ decision Topology-R7.
- ADR-0027, ADR-0047 (CANON); ADR-0074 (PROPOSED, context: TS samples are recorded, never gated).
- `tests/e2e/five_tier.py`, `tests/e2e/acceptance_record_v0100.py`,
  `tests/unit/test_five_tier_harness.py`, `src/eta_rxncat/core/run_plan_models.py`,
  `src/eta_rxncat/orchestrator/{ts_ensemble,scheduler}.py`.
- Slice 06's proof residue and the mission NOTES field note of 2026-12-04 (slice OPR.0.10.0.6).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.6 (its kept Tier 1–4 run files and its audit). Slice 05's Tier 5 run files are read
  only for the byte-equality check, and slice 05 is audited.
