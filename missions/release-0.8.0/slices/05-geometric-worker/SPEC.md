---
id: OPR.0.8.0.5
slice: 05-geometric-worker
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Run every geomeTRIC call through one code path that executes in-process or in a geomeTRIC-and-numpy-only child answered by the parent over a pipe, with a think-time inactivity watchdog and a closed failure table."
depends_on: [OPR.0.8.0.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_optimize
parent: null
hacf_touches: [src/eta_rxncat/_geometric_worker.py, "src/eta_rxncat/optimize/**", "tests/unit/optimize/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: geomeTRIC worker process, pipe protocol and inactivity watchdog

## Intent

Move every geomeTRIC call into one code path that runs either in-process (`inline`) or in a child
worker that imports only geomeTRIC and numpy, with the engine answered by the parent over a pipe,
an inactivity watchdog on the child's turn, and a closed failure table (mission R3, R4, R6, R29–R31;
G6; US-008; TJ Q-B1 A, Q-PM1 A).

Context the builder needs:
- **Today:** `optimize/geometric_impl.py`. `GeometricOptimizer._run` (:440) drives geomeTRIC's
  lower-level API (ADR-0024: `OptParams`, `Molecule`, `CoordSysDict`, `Optimizer(...)
  .optimizeGeometry()`) inside `_sandbox` (:141) and `_scratch_cwd` (:163); `_bridge` (:247) wraps
  an eta `Engine` as a geomeTRIC engine whose `calc_new` converts Bohr → Å, evaluates, appends a
  frame and tallies (`_Tally`, :239); `ladder` (:332) and `minimize` (:347) run the three-step
  recovery ladder (tric, tric_tight_trust, cartesian/hdlc), retrying on
  `GeomOptNotConvergedError`/`GeomOptStructureError` (:259-263). `optimize/__init__.py` imports
  `geometric_impl`, which imports `eta_rxncat.engines` — that is why the worker cannot live under
  `optimize/` (red team F4, measured).
- **Worker module (R29):** `src/eta_rxncat/_geometric_worker.py` (top level; owned by optimize,
  slice 01). It imports only stdlib, numpy and geomeTRIC, and holds **the only copy** of the
  geomeTRIC-call code (moved from `_run`: params, molecule, constraints text, coordinate system,
  optimizer, the seeded RNG, `enforce` when frozen atoms are set, the per-run temp cwd and the
  `geometric` logger handler with `propagate=False`). It exposes `run_job(job, evaluate) ->
  result` (pure function: `evaluate(coords_bohr) -> (energy, gradient)` is the only way out) and a
  `main()` loop for the child. `GeometricOptimizer(process="worker" | "inline")`: **this slice keeps
  the default `"inline"`** (behaviour-neutral; slice 06 flips it to `"worker"` while adopting the
  new reasons). `inline` calls `run_job` in-process with the existing bridge as `evaluate`.
- **Launch (R29):** `subprocess.Popen([sys.executable, "-I", "-c", BOOTSTRAP, <eta source root>],
  stdin=PIPE, stdout=PIPE, close_fds=True, env=<parent env + WORKER_BLAS_THREADS caps>)`.
  `BOOTSTRAP` inserts the given root (the directory that holds the parent's imported `eta_rxncat`
  package) at `sys.path[0]` and calls `eta_rxncat._geometric_worker.main()`. Never `multiprocessing`.
  The child sets `prctl(PR_SET_PDEATHSIG, SIGKILL)` via ctypes (Linux; skip elsewhere), re-checks
  `os.getppid()` against the parent pid passed in the job and exits if it changed, and exits on pipe
  EOF. The worker is started from the calling thread (PDEATHSIG fires when the creating thread
  exits). One persistent worker per `GeometricOptimizer` instance in worker mode, restarted after a
  kill; `close()` (and `__del__`/context manager) stops it; never `atexit` alone.
- **Thread cap (TJ Q-PM1 A, R6):** `WORKER_BLAS_THREADS = 4`; the child env sets
  `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS` to it. The parent's env is unchanged.
  Record it in each optimization payload as a runtime setting (e.g. `worker_blas_threads`), unkeyed
  (ADR-0016). `OptimizerIdentity` (name, installed geomeTRIC version) is unchanged.
- **Protocol (R3):** length-prefixed frames on the two pipes (1 type byte + uint32 length + body).
  Child → parent: `ready`, `eval(coords float64 bytes)`, `done(result JSON)`, `failed(kind,
  detail_code)`. Parent → child: `job(JSON)`, `result(energy float64 + gradient float64 bytes)`,
  `stop`. Raw float64 bytes, never text, for coordinates and gradients.
- **Watchdog (R4, R31):** the parent waits for each child message with `select`/`poll` on the
  child's pipe. The timer runs **only on the child's turn**: from the parent's send (job or result)
  to the next child message; the parent's engine time is excluded and recorded separately.
  `STARTUP_BUDGET_S = 60` (spawn → `ready`/first message), `INACTIVITY_BUDGET_S = 90` (each later
  child turn). On expiry: SIGKILL, `wait()`, then raise `OptimizerStallError(budget_kind, budget_s,
  last_gap_s)` carrying the last request (coords, symbols, constraint payload, eta version) so the
  stall can be replayed.
- **Failure table (R30)**, new types in `optimize/errors.py` (subclass `OptimizerError`; export from
  `optimize/__init__.py`): (1) retryable geomeTRIC error → the **parent** runs the next ladder step
  (`recovery_steps` unchanged); (2) ladder exhausted → `OptimizationFailedError` as today; (3) any
  other geomeTRIC/numpy exception in the child → `OptimizerWorkerError(kind="geometric_other:<ExcName>")`;
  (4) worker died (EOF with no `done`, non-zero/negative exit, OOM kill) →
  `OptimizerWorkerDiedError(exit_code)`; (5) inactivity → `OptimizerStallError`; (6) the engine
  raises in the parent → SIGKILL the child at once (no acknowledgement wait), then re-raise **the
  original exception object**. Nothing in this slice writes a store row; caching rules are slice
  06's.
- **Equality (PM1):** on GFN2 the worker path must equal `inline` byte for byte (final coordinates
  `tobytes()`, every per-call geometry, step count, energy repr) at the same BLAS thread count.
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm1_parent.py` / `pm1_child.py` are resolve's
  measured prototype (read for shape; do not copy blindly). Frames are captured in the parent
  exactly as `Bridge.calc_new` does today, and are equal between modes.
- **Unit tests** (`tests/unit/optimize/test_geometric_worker*.py`, offline, a fake engine; a
  fake-child mode of the worker selected by a test-only job flag for the stall shapes):
  - isolation on the **real launch path**: the child reports `sorted(sys.modules)` at exit; none of
    `eta_rxncat.engines*`, `torch`, `rdkit`, `fairchem`, `pyscf`, `cupy`; the child's
    `eta_rxncat.__file__` equals the parent's (also when the parent imported eta from a worktree
    via `PYTHONPATH`, ADR-0055);
  - one test per R30 row;
  - stall kills within budget + 5 s for: a Python busy loop, a blocking native call
    (`ctypes` libc `pause`), and a CPU-spinning native call (a huge numpy `eigh` or a ctypes busy
    loop); a parent engine that sleeps 2 × budget is **not** killed (tests patch the budgets small,
    e.g. 2 s, through a module constant);
  - startup budget fires separately from the inactivity budget;
  - after a parent SIGKILL (a subprocess harness that kills the parent), no child remains (`ps`
    or `/proc` check, retried for 2 s);
  - cwd clean (no `HT.v_*`, no temp dir left), parent logging handlers unchanged;
  - worker == inline on a real GFN2 case only in the xtb-marked test (CPU GFN2, heavy-run rule,
    4 GiB floor), with the RDKit UFF engine (offline) in the default suite.
- **Ledger:** optimize ≤ 1700 after slice 01; add ≤ 200 chars.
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

**Score: 9/10.** PM1/PM2 measured this exact design on this host (byte-identity at both thread
counts, 4–6 µs pipe round trip, budgets from think-time gaps). Residual: PDEATHSIG behaviour under
pytest's threads — the creating-thread rule is stated and tested.

## Mini-requirements

1. `_geometric_worker.py` holds the only geomeTRIC-call code; `inline` and `worker` share it.
2. The child imports nothing forbidden and imports the parent's eta.
3. The watchdog runs only on the child's turn with the two budgets; every stall shape is killed in
   budget + 5 s; a slow parent engine is not.
4. Every R30 row is raised as specified, with the original engine exception re-raised.
5. No orphan child after its run or its parent dies; cwd and logging clean.
6. Worker == inline byte for byte (UFF offline; GFN2 in the xtb test); default stays `inline`; the
   default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] Move the geomeTRIC-call code into `_geometric_worker.py`; `inline` through it; existing
  optimize tests green unchanged.
- [x] Protocol, launch, PDEATHSIG, persistent worker, `close()`.
- [x] Watchdog and the failure types.
- [x] Tests; the xtb equality test under the heavy-run rule (host check as its own call).
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** import `eta_rxncat.engines`, torch, rdkit, fairchem, pyscf or cupy in the worker, or
  launch it with `multiprocessing`.
- **DO NOT** keep a wall-time budget or use `PyThreadState_SetAsyncExc` in the worker path.
- **DO NOT** change the default to `worker`, any stage key, `OptimizerIdentity`, or the ladder steps.
- **DO NOT** read geomeTRIC source; make only the calls `_run` makes today.

## Proof contract

- [ ] The child's module list and `__file__` check from the real launch path (requirement 2).
- [ ] The stall-shape timings, the slow-engine case and the R30 test ids (requirements 3–4).
- [ ] The orphan and cwd/logging checks (requirement 5).
- [ ] The byte-equality results (UFF and GFN2), the host check, and the required checks exit 0
  (requirement 6).

## Source material

- Mission R3, R4, R6, R29–R31; ADR-0024, ADR-0053/0066 (temp cwd), ADR-0016;
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/PM127.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.8.0.1 (worker file owned by optimize; description room).
