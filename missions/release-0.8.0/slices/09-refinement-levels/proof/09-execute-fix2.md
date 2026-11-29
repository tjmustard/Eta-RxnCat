---
slice: OPR.0.8.0.9
candidate_sha: 1ed0bb4
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: fix round 2 (U4 seed-graph merge
  automorphisms); full pytest 3502 passed 4 skipped; ruff, format oracle, mypy
  exit 0"
---

# Execute proof: OPR.0.8.0.09 fix round 2 (U4)

Builder record, not a QA verdict. Start `2b02cd3`; fix commit `1ed0bb4` on top of `ed79e6f`.
Fake engines only; no DFT, UMA, GPU or E2E run.

## U4 (CANON ADR-0044: seed perceived-graph automorphisms)

- `orchestrator/refine.py`: `_merge_shapes` takes `bonds`, the seed graph `refine_ts_ensemble`
  already holds for the face check, and builds the permutations from it. It no longer perceives the
  first refined geometry.
- Test, `tests/unit/orchestrator/test_refine_kinds.py`
  `test_ts_refine_merges_on_the_seed_graph_automorphisms`: two members (`only_lowest_bool=False`).
  Both refined geometries unbond H14 of the CH2 at atom 6, so each perceives a graph other than the
  seed's; the second is the first with H14 and H15 swapped. The seed graph merges them (RMSD 0);
  a probe on this pair gave 0.0000 A under seed-graph and 1.0873 A under refined-graph
  permutations.
- Against the unfixed code the test failed: `assert [0, 1] == [0]` (exit 1).
- `test_ts_refine_never_sums_two_members_of_one_shape` changed only to pass the new argument.
- 3a (chaining, R15) unchanged, per the audit ruling.

## Commands

| Command | Exit |
|---|---|
| targeted pytest: refine_kinds, refine_scheduler, scheduler | 0: 58 passed |
| `timeout 3600 uv run pytest -q -p no:cacheprovider` (TMPDIR, ETA_RXNCAT_XTB set) | 0: 3502 passed, 4 skipped, 203 deselected (398 s) |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` (1006 files) | 0 |
| `uv run mypy` (101 files) | 0 |

Host overlap: the full run was launched while another rig's `pytest -m "not live" -n 10`
(Hypergraph-Agentic-Coding-Framework) was running, 11 G available, 1-minute load 25.6; serial CPU
unit suite, above the lead's 6 G floor (20:24Z ruling). It was not rerun on a clear host.

## Ledger and process

- `hyper_ledger.py ensure-node --from-spec` exit 0, "no change"; it skipped the glob,
  `test_scheduler.py` (owned by species_runner) and the ledger path.
- After the fix commit and a re-index (`index: ok`): `hypergraph_updater.py --from-diff 2b02cd3
  --apply --slice OPR.0.8.0.9 --json` once, without `git restore` (lead's instruction). Exit 0,
  "no change" to the ledger: cli, core, hw_probe, scaffold, scheduler, species_runner, store are
  the dirty set (cli, core, hw_probe, scaffold, store are the phantoms the audit left for the PASS
  apply-review). Radius 17 nodes. `lore_stale_candidates` empty. Unmapped: 110 paths (mission
  files, the untracked `.claude` backups, and `spec/archive/`, `spec/process/` names listed by the
  updater, not read).
- The scheduler node description still says "stub until slice 09" (for apply-review).
- No new paper is relied on.
