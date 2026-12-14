**Planned.** Slice 07 checks that no iridium structure is in the repository, by unpacking the staged tree and scanning the unpacked copy.

**What forced the replan.** Unpacking the staged tree would also unpack the candidate-output folder, which seats do not read. Those seats do not read that folder, so the scan would reach where it should not.

**What changed (commit bcfa810).** The two scans run on the repository itself, not on an unpacked copy. Until the history rewrite of 2026-12-14 they find the seven removed structure files in the history, and any other hit is a failure. The rewrite is recorded in `docs/history-rewrite-2026-12-14.md`.
