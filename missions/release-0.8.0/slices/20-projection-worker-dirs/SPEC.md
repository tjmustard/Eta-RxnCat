---
id: OPR.0.8.0.20
slice: 20-projection-worker-dirs
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Leave measured attempt wall times out of result_projection so crash recovery is equal across stores with a TS fallback, and sweep stale eta-geometric-worker dirs whose marked owner process is gone."
depends_on: [OPR.0.8.0.10]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scheduler
parent: null
hacf_touches: [src/eta_rxncat/orchestrator/scheduler.py, tests/unit/orchestrator/test_projection_fallback.py, src/eta_rxncat/optimize/worker_client.py, tests/unit/optimize/test_worker_stale_dirs.py, src/eta_rxncat/cli.py, tests/unit/cli/test_run_cli.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Projection without wall times, and stale worker dirs swept

## Intent

Make the crash-recovery claim (G4) hold whether or not a template fell back, by leaving the
measured attempt wall times out of `result_projection`. Also remove the `eta-geometric-worker-*`
directories that a SIGKILLed parent leaves behind, at the next start, by a rule that can only
remove a directory whose owner process is gone (mission R62; slice 10 audit
`qitem-20261129151259-671aa864`, items 1 and 2; `slices/10-resume-incremental/proof/10-qa.md`).

Context the builder needs:
- **Item 1 (lead decision B).**
  - **What the audit found.** The slice 10 toy plan with a TS fallback gives unequal projections
    in two separate stores. They differ only at `nodes.<ts>.fallback.attempts[*].wall_time_s`
    (0.000181 vs 0.000177 s). Same-store reruns are equal, and removing the field makes them
    equal. The cause: `result_projection` (`orchestrator/scheduler.py:153-180`) copies
    `data["nodes"]` whole, and `GraphNodeResult.fallback` is a `FallbackRecord` whose
    `FallbackAttempt.wall_time_s` (`core/enumeration_models.py:325`) is a measured time.
  - **The change.** For every node with a `fallback`, the projection drops `wall_time_s` from each
    attempt and keeps every other attempt field (`template_id`, `rank`, `outcome`, `reason`,
    `detail`). This is the same rule as `timings`, which the projection already leaves out.
  - **No other measured time is projected.** This was read at `a9f91c4`: `selectivity`
    (`SelectivityResult`, `PathwaySelectivity`), `pruning` (`PruningDecision`), `cycles`
    (`EnergeticSpanResult`) and the projected task fields carry no time. The TS member and
    exclusion `pre_relax_wall_time_s` fields live in `ts_units`, which the projection already
    ignores (R61).
  - **A guard test.** A recursive walk of the projection finds no key named `wall_time_s` or
    ending in `_wall_time_s`. A new measured field then fails here, not in an E2E.
  - **The record is unchanged.** `SchedulerRun` keeps every wall time. Only the projection drops
    them. No model, stage key, row or `canonical_json` rule changes.
  - **Consumers, read at `a9f91c4`.** Slices 11, 12, 13 and 16 never read `result_projection`
    (slice 11's exporter reads `run`, so its attempt wall times still reach RunData). Slice 14's
    kill-and-resume E2E compares projections across two stores on the `t4_endo_exo_unmapped` plan,
    which can fall back. That E2E is why slice 14 now depends on this slice. G10 and slice 10's
    same-store comparisons only get stricter.
  - **Test** (`tests/unit/orchestrator/test_projection_fallback.py`, new).
    - Import slice 10's toy harness (`tests/unit/orchestrator/test_resume_toy.py`); do not edit it.
    - Make `TSn`'s rank-1 template fall through as the audit's probe did (`"two_imag"` on the seed),
      so `TSn` falls back.
    - Run the plan twice in two separate `tmp_path` stores.
    - Assert that both records carry a `fallback` with at least two attempts, each with a
      `wall_time_s`.
    - Assert that `canonical_json(result_projection(...))` is byte-equal across the two runs.
    - Assert that the projection holds no `wall_time_s`.
    - Assert that the projection keeps each attempt's `outcome` and `reason`.
    - Negative control: put the record's attempt wall times back into a copy of each projection.
      If the two runs' times differ, the copies must compare unequal. If they happen to be equal,
      say so in the proof rather than asserting it.
- **Item 2 (sweep chosen over a known issue).**
  - **Cause.** `WorkerClient.run` (`optimize/worker_client.py:100-121`) makes its scratch root
    with `tempfile.TemporaryDirectory(prefix="eta-geometric-worker-", dir=$TMPDIR)`. A SIGKILLed
    parent cannot unwind it. The audit counted 21 such dirs after slice 10's sweep. No process
    survived, and this is not a slice 05/06 contract breach.
  - **Owner marker.** The scratch root becomes `eta-geometric-worker-<pid>-<random>`, still under
    `$TMPDIR` and still removed on a clean exit. Before the child starts, an owner file
    `owner.json` is written inside it holding:
    - `pid`;
    - `boot_id` (`/proc/sys/kernel/random/boot_id`);
    - `pid_ns` (`os.readlink("/proc/self/ns/pid")`);
    - `start_ticks` (field 22 of `/proc/<pid>/stat`).
    If any of these cannot be read, no marker is written and the dir is never swept.
  - **Sweep: `sweep_stale_worker_dirs(root) -> int`.** It runs once per process, before the first
    `run`. It only lists the direct children of the same `$TMPDIR` the client writes to; it never
    looks at another path, so another rig's own `TMPDIR` is out of reach.
  - **When a dir is removed.** All of the following must hold:
    - the name matches `eta-geometric-worker-<pid>-*`;
    - `lstat` shows a real directory (not a symlink) owned by `os.getuid()`;
    - `owner.json` parses, its `pid` equals the name's, and its `boot_id` and `pid_ns` equal this
      process's;
    - the owner is gone: `/proc/<pid>` is absent, or its `start_ticks` differ (a reused pid).
  - **Everything else is kept.** That covers a live owner (a concurrent run, this rig's or another
    user's), an unmarked or older-format dir (including the 21 already on this host), a foreign
    boot or namespace, a symlink, and anything unreadable.
  - **Removal.** `shutil.rmtree` on the checked path, never following links. An error on one dir is
    caught and that dir is kept. The sweep never fails a run.
  - **Report.** The count removed goes to a debug log line only. It is not in `SchedulerRun`, so no
    projection or stage key moves.
  - **Platforms.** On a platform without `/proc` the marker is not written and the sweep is a
    no-op.
  - **Test** (`tests/unit/optimize/test_worker_stale_dirs.py`, new, offline, `TMPDIR` set to a
    `tmp_path`). Each case below is one test:
    - A marked dir whose pid is dead is removed. Get a dead pid from a child that has exited and
      been reaped.
    - A marked dir owned by this live process is kept.
    - A marked dir with this pid but wrong `start_ticks` is removed (reused pid).
    - A marked dir with a foreign `boot_id` is kept.
    - A marked dir with a foreign `pid_ns` is kept.
    - An unmarked dir is kept.
    - A symlink named like a worker dir is kept, and its target is untouched.
    - A non-matching name is kept.
    - A dir whose owner check reports another uid (monkeypatched `os.getuid`) is kept.
    - End-to-end: a subprocess makes a `WorkerClient` job dir and SIGKILLs itself mid-job. The
      dir remains. The next `WorkerClient.run` in a fresh process removes it and leaves the
      unmarked control dir.
    - A clean `run` still leaves no dir.
    - The sweep runs once per process (a counter).
- **Two `eta-rxncat run` fixes from the slice 11 audit (mission R65, replan 13).**
  - **Optimizer errors exit with a code.**
    - The problem: `OptimizerError` subclasses (`optimize/errors.py`: `OptimizerWorkerError`,
      `OptimizerInputError`, `OptimizerWorkerDiedError`, `OptimizerUnavailableError`, and any
      other) propagate out of `run_plan`, so `run` (`cli.py:151-160`) prints a traceback.
    - The fix: add `except OptimizerError as exc: return _fail(f"optimizer_error:{type(exc).__name__}")`
      beside the `EngineError` branch. It is one `error: <code>` line, codes only, never a message
      (the `run` rule, `cli.py:16-18`), and exit 1.
    - Update the module docstring's error list.
    - The record is not written; the store keeps every completed row, so a rerun resumes.
    - Test (`tests/unit/cli/test_run_cli.py`): for each of the four types, a monkeypatched
      `run_plan` that raises it gives exactly that line on stderr, no `Traceback`, and exit 1.
  - **`run --out` decimates like `bundle`.**
    - The problem: `run --out` calls `export_scheduler_run(record, plan, store)` with no
      trajectory byte budget (`cli.py:149`), where the v0.7.0 export command passes
      `TRAJECTORY_BYTE_BUDGET` (`cli.py:111`; `review/bundle.py:47`, 10 000 000).
    - The fix: pass the same constant, so `run_data.json` is decimated by the same rule and
      slice 16 bundles it as written.
    - Test: a stub run whose trajectories exceed the budget writes a decimated `run_data.json`
      (`decimation_stride` > 1), and a small run is byte-equal to the unbudgeted export.
- **Ledger:** scheduler (`scheduler.py`, test file) and optimize (`worker_client.py`, test file);
  cli (`cli.py`, test file).
  Scheduler is at 1906 chars, above the R21 1700 cap (slice 10 audit), so compress it first, with
  the before and after counts in the proof. The recurring `files:` effect (scaffold, core, store,
  hw_probe and cli marked dirty only because they list `architecture.yml`) is left to the auditor.
  Node globs are not changed.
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
  - Edit files with Write/Edit only (no heredoc or inline-script file writes).
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency; the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** Both causes were read at `a9f91c4`, and the audit reproduced item 1 with the
field named. Residual: `/proc` fields differ across kernels; the sweep keeps any dir it cannot
read, so the failure mode is a dir left behind, never a live dir removed.

## Mini-requirements

1. `result_projection` drops `fallback.attempts[*].wall_time_s` and carries no measured time.
   `SchedulerRun` still holds every wall time.
2. The toy plan with a TS fallback gives byte-equal projections across two separate stores.
3. Worker scratch roots carry an owner marker. The sweep removes only marked dirs whose owner is
   gone on this boot and namespace, owned by this user, under this `$TMPDIR`, and keeps everything
   else.
4. After a parent SIGKILL, the next start removes that dir. A clean run leaves none.
5. No model, stage key, row or slice 01–10/18/19 test changes; the default suite is green.
6. `eta-rxncat run` exits 1 with one `error: optimizer_error:<Type>` line for every
   `OptimizerError`, and `run --out` writes `run_data.json` under the bundle's byte budget (R65).

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] `result_projection`: drop attempt wall times; projection tests.
- [x] `worker_client.py`: marked scratch root and `sweep_stale_worker_dirs`; tests.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** remove a wall time from `SchedulerRun`, `FallbackAttempt` or any stored record.
- **DO NOT** remove a directory that is unmarked, not this user's, a symlink, outside `$TMPDIR`,
  or whose owner may be alive.
- **DO NOT** edit slice 10's toy harness or any closed slice's test; import it.

## Proof contract

- [ ] The before and after projection diff on the fallback plan, plus the guard and equality test
  ids (requirements 1–2).
- [ ] The sweep test ids, one per keep and remove case (requirement 3).
- [ ] The SIGKILL-then-start test, with the dir listing before and after (requirement 4).
- [ ] The required checks exit 0 (requirement 5).
- [ ] The four CLI error-line tests and the budget test (requirement 6).

## Source material

- Mission R24, R28, R62; slice 10 audit `qitem-20261129151259-671aa864` items 1 and 2;
  `slices/10-resume-incremental/proof/10-qa.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.10 (the toy resume harness and its SIGKILL path).
<!-- END HACF GENERATED: current-state -->
