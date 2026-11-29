---
id: OPR.0.8.0.14
slice: 14-tier4-resume-hf13-e2e
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Run the Tier 4 plans on GFN2 and UMA against v0.6.0's promoted results, a SIGKILLed GFN2 run that resumes to the same projection, and 13 HF-13 commands under the cure with zero timeouts."
depends_on: [OPR.0.8.0.10, OPR.0.8.0.11, OPR.0.8.0.13, OPR.0.8.0.20]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/test_v080_tier4*.py", "tests/e2e/v080*.py", tests/e2e/plans.py, "tests/candidate_outputs/v0.8.0/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Orchestrated Tier 4 E2E (GFN2, UMA), kill-and-resume E2E (GFN2), HF-13 cure E2E (UMA)

## Intent

Run the v0.8.0 Tier 4 plans through `eta-rxncat run` on GFN2 and UMA and show they equal v0.6.0's
promoted results, show a SIGKILLed GFN2 run resumes to the same projection, and run the HF-13 unit
13 times under the out-of-process cure with zero command timeouts (mission R28, R31, R32, R41, R48;
G4, G10, G11; US-005, US-008).

Context the builder needs:
- **Plans:** slice 13's `tests/e2e/data/e2e8/*.plan.yaml`. Runner: `eta-rxncat run` (slice 11) or
  `run_plan` from a `tests/e2e/test_v080_*.py` module, one plan per command.
- **Heavy-run rule (mission §5, normative):** a blocking host check
  (`~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/hostcheck.sh <out> 12`) as its own call before
  **each** engine command, read, then launch; floor 12 GiB for every command here (UMA, and GFN2
  E2E units: the 4 GiB floor is for unit/integration only). `timeout 3600` per command (`timeout
  5400` only if a measured unit exceeds 2400 s — say so). `ETA_RXNCAT_XTB`, `ETA_RXNCAT_ACCEPTANCE=1`,
  `TMPDIR` asserted; `PYTHONFAULTHANDLER=1` for UMA; scratch cwd; no `HT.v_*` left. Order (R48):
  Tier 4 GFN2 → Tier 4 UMA → HF-13 UMA. A timeout is stop-and-report.
- **The real exo start (mission R58; replan 6).** For each engine, before the pruned-input run:
  - Relax the exo graft on that engine as the harness does (`tests/e2e/t4.py` `grafted_exo_start`).
    This is one engine command under the heavy-run rule, on its own store.
  - Build the run plan with slice 07's
    `harness_to_plan(t4_mapped_selectivity_pruned.yaml, engine, starts={endo: <fixture start>,
    exo: <that relaxed state>}, conformer_options={P1b_x: n_embed=10, seed=42})` and write it with
    the candidates.
  - Compare that run, not slice 13's pure-graft plan, against the promoted fixture. Report the exo
    start's RMSD to the pure graft.
- **G10 (both Tier 4 inputs, each engine):** compare against v0.6.0's **promoted** fixtures under
  `tests/fixtures/v0.6.0/` (read them; never write): per-pathway ensembles, the selectivity result
  and (pruned fixture) the pruning decisions. First-stage keys byte-equal (R26 parity, already
  gated offline); values within the **promoted regression bounds** the v0.6.0 E2E used (find them
  in `tests/e2e/regression.py`/`t4.py`; never widen one). Later-stage keys differ wherever an
  earlier geometry differs under the worker's 4-thread cap (TJ Q-PM1 A) — report how many differ,
  do not gate on them.
- **Threads (mission R6, R56; replan 4).** The promoted fixtures were made inline at the parent's
  host threads; these runs use the default worker (4 BLAS threads for geomeTRIC) with the parent's
  thread variables (`OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS`) **unset**, so
  the engine runs at host threads as in v0.6.0. Record in each run's evidence the parent's three
  variables (unset or value), `os.cpu_count()`, and that the worker ran at 4.
- **Attribution of a value outside a promoted bound (R56).** Before calling it a regression,
  rerun that unit (the one species or pathway, on a fresh store, its own host check, one command
  at a time) twice with `process="inline"`: (1) the parent at host threads (variables unset),
  (2) the parent with all three variables set to 4.
  - (1) within the bound and (2) reproducing the worker value (same minimum; energy within the
    bound of the worker's): **thread-attributed**. Stop and report the three values and geometries'
    RMSD to the lead; TJ decides at Phase 3. It is never counted as a pass.
  - Anything else (for example (1) also outside the bound): a **regression**, stop-and-report.
  - Never widen a bound, and never rerun until a value passes.
- **Kill-and-resume E2E (G4, GFN2 only):** run the `t4_endo_exo_unmapped` GFN2 plan in a
  subprocess, SIGKILL it once mid-run (after a fixed number of completed tasks read from the store,
  chosen so a geomeTRIC worker is alive), check no worker child remains and the sidecar lock is
  free, resume on the same store, and compare `result_projection` byte for byte with the
  uninterrupted run's (canonical JSON). Extra engine calls ≤ the interrupted task's. The two
  runs use separate stores and the plan can fall back, so this relies on slice 20's projection,
  which leaves attempt wall times out (R62). After the resume, no marked
  `eta-geometric-worker-<pid>-*` dir of the killed run remains in `$TMPDIR`: the resume's start
  sweeps it (slice 20). List the dirs before and after in the proof.
- **Stalls in the reports (mission R57).** A stall has no store row; take it from
  `TSEnsembleRun.stalls` and the run's exclusion and attempt codes. Count the old timeout codes
  and the stall codes (`pre_relax_failed:OptimizerStallError`, `graft_pre_relax_stall`,
  `optimizer_worker_died`, `optimizer_stall`) in every `tests/e2e/v080*.py` helper. Reuse
  `tests/e2e/v070.py`'s helpers as slice 13 made them stall-aware, never a copy that predates that.
- **The HF-13 start (mission R67; replan 15, lead B).** The committed
  `tests/e2e/data/e2e8/hf13_ts1b_x_graft.uma` plan starts TS1b_x from the **unrelaxed pure
  graft** (its `SOURCES.md` says so). The v0.6.0 replan-3 runs that stalled started from
  `t4.grafted_exo_start`: relaxed on UMA, core `[1,2,3,5]`, maxiter 200. The cure must be shown on
  the input that stalled.
  - Add one argument to `tests/e2e/plans.py`:
    `hf13_plan(starts: Mapping[str, MolecularState] | None = None)`, the pattern of
    `harness_to_plan`'s R58 `starts`. Given labels override `tier4_mapped_plan("uma")`'s
    defaults, and only `exo` affects the unit. With no argument the plan is byte-equal to today's,
    so the committed plan file and slice 13's renderer and plan tests stay unchanged. Nothing
    else in `plans.py` changes. Test the argument offline in `tests/e2e/test_v080_tier4_hf13.py`:
    the default is equal to the committed plan, and a supplied exo state reaches TS1b_x's start.
  - Reuse the UMA exo start that the Tier 4 UMA pruned run relaxes (the "real exo start" bullet
    above: the same `grafted_exo_start`, engine and recipe). Relax once, so no extra heavy command.
    Build `hf13_plan(starts={"exo": <that state>})` and write the built plan, with the start's
    RMSD to the pure graft, beside the HF-13 candidates.
  - The committed plan file stays unchanged, as the offline pure-graft input.
- **G11 HF-13 (UMA):** that built HF-13 plan × N = 13 commands, each on a **fresh** store (stalls
  are not cached, R32), each its own host check. **The cure holds** when, in every command:
  - there is no command timeout;
  - the run completes (`run_plan` returns a `SchedulerRun`, with no traceback);
  - there are 0 stalls, or every stall is killed within its budget (90 s inactivity / 60 s
    startup) and recorded as an uncached failure, with its code in the record's exclusions or
    attempts and a `StallEntry` holding its last request, and no store row;
  - the run carries on past each stall to the node's remaining samples and templates.

  A TS node whose samples all stall ends as a recorded failure with its code, and that still
  counts as the cure holding. Report: stall count, time lost, max think gap (from the records),
  and per-command wall.
- **Candidates (ADR-0027):** every run writes its `scheduler_run.json`, `run_data.json` and the
  per-run proof into `tests/candidate_outputs/v0.8.0/<run>/` via the existing candidate-dir
  mechanism (`tests/e2e/candidates.py`; `ETA_RXNCAT_CANDIDATE_DIR`). Commit candidates in a
  candidates-only commit (checked with `git show --stat`), separate from code. Never read another
  run's candidates.
- **Usage limit ("Run all, accept the stop"):** one command per unit; after each unit, commit or
  record its state on the slice row so a stop loses at most one unit.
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

**Score: 9/10.** Inputs are offline-gated (slices 07, 13); PM2 measured the HF-13 unit's cost
(1.5–4.5 min per replay) and the cure's gaps; v0.6.0's walls bound Tier 4. Residual: real walls on
a shared host, measured per unit with the stop rule.

## Mini-requirements

1. Both Tier 4 inputs on GFN2 and UMA equal the promoted v0.6.0 results within their bounds, with
   first-stage keys byte-equal; later-stage key differences counted.
2. The GFN2 kill-and-resume projection is byte-equal, with no orphan and a free lock.
3. HF-13: 13 commands from the UMA-relaxed exo start (R67), with 0 timeouts, every run completing,
   and every stall killed in budget and recorded uncached; the report is written.
4. Candidates are committed alone; every command has its host check.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `tests/e2e/test_v080_tier4.py` (and helpers) with the comparisons; offline dry checks.
- [x] Tier 4 GFN2 runs (per unit: host check, run, commit).
- [x] Kill-and-resume GFN2.
- [x] Tier 4 UMA runs.
- [x] HF-13 × 13.
- [x] Report; candidates-only commit; code commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** widen a promoted bound, edit a fixture, or promote a candidate.
- **DO NOT** run two engine commands at once or skip a host check.
- **DO NOT** reuse a store across HF-13 commands.

## Proof contract

- [ ] The G10 comparison table per input × engine, the parent thread record, and any R56
  attribution reruns with their three values (requirement 1).
- [ ] The kill-and-resume projection sha256s, orphan and lock checks (requirement 2).
- [ ] The `hf13_plan(starts=)` offline test, the built HF-13 plan with its exo start's RMSD to the
  pure graft, and the HF-13 table (command, wall, stalls, max gap, exit) (requirement 3).
- [ ] Each command's host check file and the candidates-only commit stat (requirement 4).

## Source material

- Mission R6, R28, R31, R32, R41, R48, R56, R57, §5 Heavy-run rule; ADR-0027; v0.6.0 promoted fixtures;
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM127.md`.

## Intent visual

N/A (non-visual slice; its runs are viewed in slice 16's bundle).

## Status

- compiled

## Dependencies

- OPR.0.8.0.10 (resume harness), OPR.0.8.0.11 (CLI/export), OPR.0.8.0.13 (plans),
  OPR.0.8.0.20 (projection without wall times, stale worker dir sweep; R62).
