## Context

v0.8.0 runs a whole `ReactionGraph` (plan PR #15). ADR-0004 lets reaction graphs hold cycles, and
ADR-0052 put enumeration input in a plan beside graph schema 1. Resume existed only implicitly, and
two runs could write one store. ADR-0002 says a store creates nothing but itself. Resolve measured
(PM7) that a lock fd opened on the SQLite file drops the process's SQLite POSIX lock when it is
closed (600/600 trials), while a sidecar lock file had no interference.

## Decision

- **RunPlan beside schema 1.** A `RunPlan` binds each graph node to levels, species/TS bindings
  (with embedded seed geometries), ensemble options and optional cycles; the graph is embedded and
  paths are resolved at load, never stored.
- **The task DAG is not the reaction graph.** Tasks are (node, template, component, level, stage);
  reaction edges never order tasks.
- **Store as checkpoint.** Rerunning a plan on its store resumes it; an added level computes only
  new tasks. Equality across runs is on `result_projection` (computed and cached both count as done).
- **Run lock (supersedes ADR-0002, restating it).** ADR-0002 holds unchanged — status enum, completed
  rows immutable except by `invalidate()`, `user_version = 1`, WAL, `busy_timeout=5000`, no default
  path, canonical JSON payloads — with one change: a scheduler run creates `<store>.lock` beside the
  store and holds `flock(LOCK_EX|LOCK_NB)` on it for the run, taken before the store opens and
  released after it closes; a second run gets `StoreInUseError` at once. The SQLite file itself is
  never flocked. Network filesystems are refused.

## Consequences

- A killed run resumes to the same answer at the cost of the interrupted task; two runs cannot write
  one store.
- One extra empty file sits beside each store a scheduler has used; its presence means nothing, only
  the flock does.
- Supersedes ADR-0002 (restated above with the sidecar lock).
