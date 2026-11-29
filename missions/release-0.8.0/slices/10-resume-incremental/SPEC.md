---
id: OPR.0.8.0.10
slice: 10-resume-incremental
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Prove the store is the checkpoint: a run SIGKILLed at every engine-call index resumes to the same result projection with no orphan worker, and an added refinement level computes only its own tasks."
depends_on: [OPR.0.8.0.8, OPR.0.8.0.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: ["tests/unit/orchestrator/test_resume*.py", pyproject.toml, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Kill-and-resume and incremental-stage harness

## Intent

Prove that the store is the checkpoint: a scheduler run SIGKILLed at every engine-call index of a
toy plan resumes to the same `result_projection` with bounded extra calls and no orphan worker, and
a plan with an added refinement level computes only the new tasks (mission R24, R28, R44; G4, G5;
US-005, US-006).

Context the builder needs:
- **Under test:** `orchestrator/scheduler.py` `run_plan` and `result_projection` (slice 08),
  refinement levels (slice 09), the sidecar lock (slice 08), the geomeTRIC worker (slices 05–06).
- **Harness** `tests/unit/orchestrator/test_resume*.py` (offline, default suite unless the wall
  budget below forces a marker): a toy plan with ≥ 2 tiers, a typed rule, one species fallback, one
  refinement level and a cycle, on a **fake engine** supplied through the private `_engine_factory`
  seam (R44), with the geomeTRIC path exercised in `worker` mode on the RDKit UFF engine for at
  least one optimisation so a real child exists when the kill lands.
  1. An uninterrupted run gives projection P and a total engine-call count C.
  2. For every k in 1..C: a subprocess (`python -I -c …` importing eta from the same source root)
     runs the plan on a fresh copy of the empty store with the fake engine set to `os.kill(os.getpid(),
     SIGKILL)` at call k; then the parent checks no worker child of that subprocess survives
     (`/proc` scan by ppid and by the worker's command line, retried for 2 s), and that the sidecar
     lock is free; then a resume run on the same store gives projection P byte for byte (canonical
     JSON), with extra calls ≤ the calls of the task that was interrupted.
  3. A second run started while the first holds the lock gets `StoreInUseError` in < 1 s.
  4. **Incremental (G5):** the completed plan plus one added refinement level: opt/freq hits = N,
     misses = 0; rows created only for the new level's tasks (row count by stage kind before/after).
- **Bound the runtime:** measure C and the per-k wall first; if the full sweep exceeds 120 s in the
  default suite, keep every k but mark the sweep `slow` (registered marker, ADR-0019 policy) and
  run a fixed sample of k (first, last, one per task boundary) in the default suite. State the
  numbers.
- **Determinism:** the projection excludes `timings`; the fake engine is deterministic; no clock in
  the projection.
- **Ledger:** scheduler (`test_resume*.py` is its glob).
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** The projection is defined (R28) and the kill point is deterministic via the
factory seam. Residual: the sweep's wall time, measured first with a stated fallback.

## Mini-requirements

1. For every k the resumed projection equals P byte for byte, with bounded extra calls.
2. No worker child and no held lock remain after any kill.
3. A concurrent second run is refused in < 1 s.
4. An added level creates only its own rows; opt/freq all hits.
5. The default suite is green within its time budget.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] The toy plan and fake engine; measure C and the per-k wall.
- [x] The kill sweep, orphan and lock checks.
- [x] The incremental test.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add a test flag to `run_plan` beyond the private factory seam.
- **DO NOT** compare `timings`, or collapse `cached` into `computed` in the raw record.
- **DO NOT** run a real engine here (UFF via RDKit only).

## Proof contract

- [ ] C, the per-k results table (k, extra calls, projection sha256, orphan check) (requirements
  1–2).
- [ ] The refusal timing (requirement 3).
- [ ] The row counts by stage kind before/after the added level (requirement 4).
- [ ] The suite wall and the required checks exit 0 (requirement 5).

## Source material

- Mission R24, R28, R44; red team F6, F21; draft G4/G5.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.8 (scheduler), OPR.0.8.0.9 (refinement levels).
