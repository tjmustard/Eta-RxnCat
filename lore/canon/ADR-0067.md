## Context

HF-13: geomeTRIC's pre-relaxation can loop in numpy between engine calls (3 of 13 UMA TS1b_x graft
runs in v0.6.0). ADR-0048 bounded it with an in-process wall budget interrupted by
`PyThreadState_SetAsyncExc`, ADR-0051 load-scaled that budget and added a stall cap, and ADR-0024
kept geomeTRIC in-process on its lower-level API. The in-process guard depends on host load, cannot
stop a stall inside one native call, and left two edge cases (a leaked temp dir, a partly marked
step). TJ chose Q-B1 A: "geomeTRIC in a child process; the engine stays in the parent over a pipe; an
inactivity watchdog. A new ADR supersedes ADR-0048/0051's budget and amends ADR-0024's in-process
wording. Measure byte-identity before the build."

Resolve measured (v0.8.0 PM1/PM2): GFN2 results in a child are byte-identical to in-process at the
same BLAS thread count; the child's default 20-thread OpenBLAS makes think gaps between engine calls
grow 14-26x under load (the HF-13 signature), while 4 threads keep the max gap at 4.5 s idle or
loaded. TJ chose Q-PM1 A: cap the child at 4 threads.

## Decision

- **Lower-level API (restates ADR-0024).** geomeTRIC is driven only through `OptParams`,
  `Molecule`, `CoordSysDict` and `Optimizer(...).optimizeGeometry()`, never `run_optimizer`; the
  three-step ladder is recorded in `recovery_steps`; engine errors propagate.
- **Out of process.** That code runs in a child (`eta_rxncat._geometric_worker`), launched with
  `subprocess` and `-I`, importing only stdlib, numpy and geomeTRIC; the engine stays in the parent
  and answers over a pipe as raw float64. The child has its own temp cwd and logging, so the
  parent's handlers and cwd are never touched. `inline` mode runs the same code in-process for
  tests. The child's BLAS threads are capped at 4 (child env only, a recorded runtime setting); the
  optimizer identity and stage keys are unchanged.
- **Inactivity watchdog (supersedes ADR-0048 and ADR-0051's budget).** No wall budget. The timer
  runs only on the child's turn: 60 s to the first message, 90 s for each later turn. On expiry the
  child is SIGKILLed and `OptimizerStallError` records the budget, the last gap and the last request.
- **Not cached.** A stall or a worker death writes no store row (both are host or noise events); a
  rerun retries. A pre-relax stall excludes the member `pre_relax_failed:OptimizerStallError`; a
  graft pre-relax stall stops the node `graft_pre_relax_stall`; a species stall drops the conformer
  `optimizer_stall`; a worker death stops the node `stopped:optimizer_worker_died`.
- **Stall cap (restates ADR-0051's).** `max_pre_relax_timeouts` (k = 2 in the fallback runner)
  reports, not stops, and counts old `PreRelaxTimeout` rows and new stalls together.
- **No orphans.** PDEATHSIG, a parent-pid re-check and pipe EOF end the child with its parent.

## Consequences

- A stall costs at most 90 s and is independent of host load at the capped thread count; a native
  stall is killed too.
- Results under the cap differ from 20-thread results in the last bits (about 1e-15 Å); existing
  caches stay valid because keys hash inputs.
- Old cached `PreRelaxTimeout` rows still load and replay; `PreRelaxTimeout` stays importable.
- Supersedes ADR-0048, ADR-0051 and ADR-0024 (their surviving clauses are restated above).
