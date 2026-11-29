---
id: OPR.0.8.0.6
slice: 06-cure-adoption
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Make the geomeTRIC worker the default, map stalls and worker deaths onto uncached pre-relax, fallback and species codes with the stall cap counting old and new stalls, and delete the in-process deadline."
depends_on: [OPR.0.8.0.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_selectivity
parent: null
hacf_touches: [src/eta_rxncat/optimize/geometric_impl.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/orchestrator/_deadline.py, src/eta_rxncat/orchestrator/ts_fallback.py, src/eta_rxncat/orchestrator/species.py, "tests/unit/orchestrator/**", "tests/unit/optimize/**", CHANGELOG.md, spec/compiled/architecture.yml, tests/e2e/t4_flexible.py, tests/e2e/test_t4_flexible_helpers.py, tests/e2e/test_t4_flexible.py]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Adopt the out-of-process cure; retire the in-process deadline

## Intent

Make the geomeTRIC worker the default, map its stall and worker-death outcomes onto the pre-relax,
fallback and species reason codes without caching them, keep the stall cap counting old and new
stalls, and delete the in-process `PyThreadState_SetAsyncExc` deadline (mission R5, R30, R32, R33;
G6, G11; US-008; TJ Q-B1 A; v0.7.1 known issue R41).

Context the builder needs:
- **Default flip:** `GeometricOptimizer()` now means `process="worker"` (slice 05 built both modes).
  Callers keep constructing `GeometricOptimizer()` (`tests/e2e/e2e_env.py:47`, `tests/e2e/t4.py:167,
  543, 662`, `tests/e2e/v070.py:362`); unit tests that need speed may pass `process="inline"`.
- **The flip changes results (mission R6, R56; replan 4).** At equal BLAS thread counts worker and
  inline are byte-equal (slice 05), but the worker runs at 4 threads and an inline run at the
  parent's host threads (20 here), and on a soft constrained case that can converge to a different
  minimum (slice 05 audit: UFF T1 dihedral, 2.51 Å, 0.015977 vs 0.022438 Eh). This is accepted and
  documented, never keyed:
  - Write a CHANGELOG `[Unreleased]` "Changed" entry: the default is now the worker at 4 BLAS
    threads; converged geometries and energies can differ from v0.7.1's inline runs at host
    threads (that dependence existed before, unkeyed); keys and caches are unchanged; a store may
    hold both kinds of row under one key, and `worker_blas_threads` in a result's options marks a
    worker row (an inline row has none). Cite the slice 05 audit measurement.
  - Add a unit test that a worker result's recorded options carry `worker_blas_threads == 4` and an
    inline result's carry no such field, so mixed rows stay readable.
  - Do not add a thread field to any key or keyed option.
- **Pre-relax (`orchestrator/ts_ensemble.py`, `_PreRelax.run` :325-370):** today it wraps
  `relax_constrained_core` in `with deadline(budget_s)` and catches `PreRelaxTimeout` →
  `pre_relax_failed:PreRelaxTimeout`, caching a completed failure row with `budget_s`, `load1`,
  `budget_kind`. New:
  - remove the `deadline` wrapper and the budget computation (`effective_budget_s`);
  - catch `OptimizerStallError` → reason `pre_relax_failed:OptimizerStallError` (matches
    `_EXCLUSION_REASON`, `core/selectivity_models.py:37`, no regex change); the member is excluded
    for this run and **no store row is written** (R32); its `budget_kind`, `budget_s`, `last_gap_s`
    and wall go into the run's in-memory exclusion record (`TSEnsembleRun`/metrics, whatever the
    excluded-sample record is today — find it), so RunData can show them;
  - catch `OptimizerWorkerDiedError` → raise out of the ensemble (no row): the caller stops the node
    `stopped:optimizer_worker_died` (fallback runner below; the scheduler in slice 08);
  - `OptimizerWorkerError(kind)` propagates unclassified and uncached, as an arbitrary geomeTRIC
    exception does today;
  - the existing `CoreDisplacementError`/`OptimizationFailedError`/`ScfConvergenceError`/
    `EngineRuntimeError` branches are unchanged (they still cache, as today);
  - a cached old row with `failed_reason = pre_relax_failed:PreRelaxTimeout` still loads and
    replays (the read path at :325-327 is unchanged).
  - The keyword `pre_relax_budget_s` on `run_ts_ensemble_detailed` and the public
    `run_ts_ensemble`: keep it accepted for one version, documented as ignored (the watchdog budgets
    are module constants), with a `DeprecationWarning` when not `None`/default; `validate_budget`
    may stay for that check. Do not change any keyed option.
- **Stall cap (R33):** `max_pre_relax_timeouts` keeps its name and now counts both
  `pre_relax_failed:PreRelaxTimeout` and `pre_relax_failed:OptimizerStallError` (:514-516). Test
  with a store holding one old timeout row and a run that stalls once: the count reaches 2.
  `FALLBACK_MAX_PRE_RELAX_TIMEOUTS = 2` unchanged.
- **Fallback runner (`orchestrator/ts_fallback.py` :357-358):** the graft pre-relax stall maps to
  `graft_pre_relax_stall`, which **stops** the node like `graft_pre_relax_timeout` (kept for old
  rows); a worker death stops it `stopped:optimizer_worker_died`. Neither is cached. The R4
  allow-list (`falls_through`, :70) is unchanged — neither code falls through.
- **Species (`orchestrator/species.py`, the geometry_opt path near :372-396):** a stall drops the
  conformer with reason `optimizer_stall` and writes no row; a worker death propagates (the species
  run stops; slice 08 records `stopped:optimizer_worker_died`). Add `optimizer_stall` to every place
  the drop reasons are enumerated or documented.
- **`orchestrator/_deadline.py`:** delete `deadline`, `_send`, `effective_budget_s` and the
  `PyThreadState_SetAsyncExc` code; keep `PreRelaxTimeout` (class only, docstring: "kept so old
  cached rows and imports resolve; v0.8.0 raises nothing of this type") and `validate_budget` if the
  deprecation check uses it. Update `tests/unit/orchestrator/test_deadline.py` and
  `test_ts_ensemble_guards.py`: tests of the deleted mechanism are removed with a one-line reason
  each in the proof; tests that guard behaviour that remains are rewritten against the worker
  (e.g. `test_a_stalled_pre_relax_is_excluded_and_the_ensemble_continues` uses a fake stalling
  child with a small patched budget).
- **R41 edge cases** (v0.7.1 known issues): a deadline inside temp-dir cleanup leaking one directory,
  and inside step marking leaving a step partly marked. Both need an asynchronous exception in the
  parent, which no longer exists. Add a test that a killed worker leaves no temp dir in the parent's
  `TMPDIR` and that the parent's frames are complete for every evaluation it answered.
- **Docs:** update the docstrings that describe the 600 s guard (`ts_ensemble.py:81-90`,
  `run_ts_ensemble_detailed` args :698-705, `ts_fallback.py:279`).
- **RunData:** the new codes are `Code`-typed strings (mission R27); the lenient-reader test is
  slice 11's. Nothing in `review/` changes here.
- **Ledger:** selectivity (1616) and species_runner (≤ 1700 after slice 01) — compress first if
  above 1700.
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

**Score: 9/10.** Every call site was read at `9bc070c`. Residual: where the excluded-sample record
lives in `TSEnsembleRun` — the slice finds it and adds fields additively; if no in-memory record
exists, it adds one and states it.

## Mini-requirements

1. `GeometricOptimizer()` runs in the worker; the deadline mechanism is gone; `PreRelaxTimeout`
   still imports.
2. A pre-relax stall excludes the member as `pre_relax_failed:OptimizerStallError` with no store
   row; a rerun retries it.
3. A graft pre-relax stall stops the node `graft_pre_relax_stall`; a worker death stops it
   `stopped:optimizer_worker_died`; neither is cached nor falls through.
4. A species stall drops the conformer `optimizer_stall` with no row.
5. The cap counts old timeouts and new stalls together.
6. Old cached `PreRelaxTimeout` rows replay unchanged; no stage key changes.
7. The CHANGELOG states the R56 result change, and the provenance test passes (R56).
8. The default suite and the Tier X integration suite are green (heavy-run rule, 4 GiB floor).

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] Default flip; `_PreRelax` changes; fallback mapping; species mapping.
- [x] `_deadline.py` reduction; deprecation of `pre_relax_budget_s`; docstrings.
- [x] Tests (fake stalling child, old-row replay, cap counting, R41 cases); rewrite or remove the
  deadline tests with reasons.
- [x] CHANGELOG `[Unreleased]` R56 entry; the provenance test.
- [ ] Required checks; Tier X run (host check as its own call first); commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** cache a stall or a worker death, or let either fall through.
- **DO NOT** change `_EXCLUSION_REASON`, any stage key, any keyed option, or the R4 allow-list.
- **DO NOT** remove `PreRelaxTimeout` or break the read of an old timeout row.
- **DO NOT** keep any wall-time budget or `PyThreadState_SetAsyncExc`.

## Proof contract

- [ ] Test ids for requirements 2–6, each failing at the slice start and passing after.
- [ ] The list of removed deadline tests, each with its reason (requirement 1).
- [ ] The store row counts before/after a stalled run (no new row) (requirements 2–4).
- [ ] The CHANGELOG entry and the provenance test id (requirement 7).
- [ ] The required checks exit 0 and the Tier X junit (0 failed, 0 skipped) with its host check
  (requirement 8).

## Source material

- Mission R5, R6, R30, R32, R33, R56; slice 05 audit (thread finding); ADR-0048, ADR-0050, ADR-0051 (superseded by PROPOSED ADR-0067 at compile, pending
  TJ); CHANGELOG [0.7.1] known issues (HF-13, R41).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.5 (the worker and its failure types).
