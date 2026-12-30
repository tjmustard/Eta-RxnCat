---
slice: OPR.0.10.7.9
candidate_sha: cf2adc3
artifact_type: guard
verdict: PASS
money_evidence: "hidden-9 (Cheong xyz) suite 6441 passed exit 0; si 6442 / nosi 6305 / noextras 6302 passed exit 0; 3 Tier 5 plan digests = slice 05; 13 of 14 old tests/data files absent, 1 hit ruled (slice 10 FILES.csv line 135); by-hand: T5 uma/gfn2 and crest stage fail only on ruled or pre-existing rows"
---

# Slice 09 (OPR.0.10.7.9): Cheong 2004, Tier 5 plans, fixtures and tests on our own structures

Start `c49451a`. Code commit `cf2adc3` (17 test, plan and data files; no `src/` change, nothing pushed). HACF v0.6.18.
Every pytest and engine run was a host-line job (`hacf-host.py job run --job s0107-09-<label> --rig eta-rxncat-hacf --ram-mb <N> --wait-s 3600 [--gpu] -- bash -c "<host check> && pytest ..."`): CPU jobs 4096 MiB, UMA `--gpu` at 22528 MiB. Scratch is `<scratch>/s09/`. No coordinate is printed here. `tests/e2e/data/e2e9/xyz` (Cheong 2004's SI) was never opened; it was deleted by name in a throwaway worktree only.

## 1. The 14 old `tests/data/` files, by sha256 (Start `c49451a`)

The 14 are the 11 `tests/data/ts_h_relabel/*.xyz` (blobs before `0501844`) and three `tests/data/crest/` files (`TS_proline_N.N_Anti_12.uma.m1.xyz`, the two `*.crest_conformers.xyz`; blobs before `58775f1`). `<scratch>/s09` script `old14.py` (git blobs piped to sha256; names and hashes only): 14 distinct sha256; 4201 tracked files hashed at `c49451a`, `spec/archive` and `tests/candidate_outputs` skipped (so this says nothing about those). **Hits: 1.**

- `tests/fixtures/v0.10.0/t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1.xyz` is byte-identical to the old `tests/data/crest/TS_proline_N.N_Anti_12.uma.m1.xyz`.
- Ruling (lead, 2026-12-30 13:5xZ): the file is on slice 10's list, FILES.csv line 135 (Cheong 2004, same blob `7b358a5` as line 4, the old `tests/data/crest` copy), inside slice 10's 238. **Removed in slice 10.** 09 passes this check with that one named exception and does not touch the file.
- The other 13: absent.

## 2. `TS_dma_O` (§1a): tests changed, by name

O-13 was the only template of `TS_dma_O` (TJ dropped it 2026-12-21; "DMA test without gate: FINE", 2026-12-22). `five_tier.T5_TS_NODES` now holds 4 nodes. In `tests/unit/test_five_tier_harness.py`:

| Test or table | Old | New |
|---|---|---|
| `T5_TS_NODES`, per-node G table | 5 nodes, `TS_dma_O: 22.0` | 4 nodes; the N-14 docstring and node-count assert say so |
| `dma_O13_ts_gate`, `dma_gap_negative` | pass | recorded outcome `NO_O13_ROWS`: gfn2 `not_computable`, uma `fail`, note `no_node:TS_dma_O` |
| `dma_gap_literature` | report | gfn2 and uma `not_computable` |
| `BREAKS` / `REPORT_CHANGES` entries that mutated those three | present | removed (by name: the `t5.dma_O13_ts_gate`, `t5.dma_gap_negative` and `t5.dma_gap_literature` tweaks, and the `dma_gap_negative` case in the parametrized window test) |
| `t5.spectator_rings_intact` | broke `TS_dma_O` | breaks `TS_dma_N` |
| `_t5_node_outcome(ev, "TS_dma_O")` | `computed...` | `not_run`; `TS_proline_O` checked as computed |
| failure asserts | `ft.failures(results) == []` | `_unexpected(results)` (all fails except the two recorded rows) |

## 3. Module map (collect-only, same marks `not oracle`; jobs `ca` at `cf2adc3`, `cb` at the 09 parent `87edf82`)

| Module | Before | After |
|---|---|---|
| tests/unit/test_five_tier_harness.py | 177 | 170 |
| tests/e2e/test_e2e9_tier5_data.py | 54 | 57 |
| tests/e2e/test_e2e9_five_tier.py | 22 | 20 (`TS_dma_O` node params leave: one per engine) |
| tests/unit/orchestrator/test_seeds_only_window.py | 27 | 27 |
| tests/unit/orchestrator/test_shipped_plan_keys_v0106.py | 6 | 6 |
| tests/unit/test_dump_stability.py | 274 | 274 |
| tests/integration/test_seams_offline.py | 8 | 8 |

Total 568 before, 562 after. Slice 08's audit (hidden-23 run) found every remaining failure in `test_e2e9_tier5_data`, which this slice reworks; with the Cheong xyz files hidden here the whole default suite passes (section 7). I did not re-derive the 23-module list.

## 4. Digests and stage keys: old, new, slice 05

| plan | old (Cheong) | new = slice 05 |
|---|---|---|
| t5.gfn2 | 63b18011 | f1a9114f |
| t5.uma | a1e4980e | 34814bb7 |
| t5.crest.uma | 42ddb89d | efaa81ca |

Frozen-digest pin in `test_dump_stability`: `6732f148` becomes `f5aee77d` (the `TS_dma_O` entry left). The three plan pins in `test_shipped_plan_keys_v0106` and the two `test_seeds_only_window` rows moved to the new digests and stage keys; the key rows in that file carry new stage-key values (`70d84437` twice and `2d8153a1`). Plans were regenerated from our structures by `test_e2e9_tier5_data.py` (LITERATURE table, our sha pins, a crest twin builder), not by bytes: compared by plan digest against slice 05's `SHA256SUMS`.

## 5. R30: expected values that moved

Only pins that named the old plans or the dma node: the three plan digests, the frozen dump digest, the key table rows above, `T5_TS_NODES` and the G table, and the `NO_O13_ROWS` recorded outcomes. No limit, window or tolerance moved (`git diff` of the 17 files shows the per-node G table losing its `TS_dma_O` entry and no other bound edited).

## 6. By-hand modules (job, exit, result)

| Module | Job | Exit | Result |
|---|---|---|---|
| unit2 (harness, `acceptance_record_v0100`, tier5_data) | `s0107-09-unit2` | 0 | 248 passed |
| `test_crest_stage` (`-m crest`, `ETA_RXNCAT_CREST`=3.0.2) | `s0107-09-crest2` | 1 | 3 passed, 1 failed: `test_a_one_atom_list_is_accepted`, `CrestRunError ... ERROR STOP`. Same failure at Start: job `crest3`, worktree at `c49451a`, 1 failed in 0.15 s. **Pre-existing** (CREST 3.0.2 single-atom list). |
| `test_e2e9_five_tier` t5 gfn2 (`-k t5.gfn2`) | `s0107-09-t5gfn2` | 1 | 5 passed (the four node tests and the tier test); `test_t5_assemble[t5.gfn2]` fails on an extra `main` entry in `runs/`: **pre-existing** (slice 08 proof, base5) |
| `test_e2e9_five_tier` t5 uma (`-k t5.uma`, `--gpu`) | `s0107-09-t5uma` | 1 | 4 passed (3128 s); `test_tier[t5.uma]` fails on exactly `dma_O13_ts_gate` and `dma_gap_negative` (`no_node:TS_dma_O`), the rows ruled in advance (slice 05, TJ 12-22); `test_t5_assemble[t5.uma]`: same extra `main` entry, pre-existing |

Not verdicts (my setup): `crest` (exit 5: the `crest` mark was not given, 4 deselected; rerun as `crest2`); the first `t5uma` and `t5gfn2` submit (exit 4, `-k` split by my wrapper; resubmitted with a space-free `-k`). The first `t5uma` attempt was refused once for a busy GPU and resubmitted by the wrapper.

## 7. Suites, hidden run and gates

| Run | Command (host job) | Exit | Result |
|---|---|---|---|
| hidden-9 | `hid`: worktree `87edf82` + this slice's test diff, the 9 `tests/e2e/data/e2e9/xyz` files deleted, default suite | 0 | 6441 passed, 1 skipped, 259 deselected (one below main: untracked `test_hacf_readme.py`) |
| si | `si`, main tree, SI dir set | 0 | 6442 passed, 1 skipped, 259 deselected |
| nosi | `nosi`, `env -u ETA_RXNCAT_SI_DIR` | 0 | 6305 passed, 138 skipped, 259 deselected |
| noextras | `noextras`, scratch venv from `uv sync --frozen` without extras, numpy 2.5.5 | 0 | 6302 passed, 141 skipped, 259 deselected |

Gates at the tree after `cf2adc3`: `uv run --no-sync ruff check .` exit 0; `ruff format --check --extend-exclude spec/archive --extend-exclude spec/process .` exit 0 (1808 files); `mypy` exit 0 (118 files); `python3 .agents/scripts/hyper_lore.py validate` exit 0; `python3 tools/publish_scrub.py` exit 0 (4795 files, 0 violations, rerun after this proof).

## 8. Ledger

`hyper_codegraph.py index` exit 0. `hyper_ledger.py ensure-node --from-spec` for `eta_rxncat_species_runner`: "no change" (30 file entries before and after; no glob lost). `hypergraph_updater.py --from-diff 87edf82..cf2adc3 --slice OPR.0.10.7.9 --apply --json`, once, exit 0: dirty `core`, `integration`, `mapping`, `scaffold`, `species_runner`; 21 nodes in the radius; `unmapped` empty; no stale lore.

## 9. Deviations and rulings for the auditor

- **Seed redirect removed** (lead ruling 2026-12-30 10:3xZ): the `conftest`/`our_structures`/`our_seeds`/`fixtures`/`m1`/integration seed redirect that mapped Cheong's seed to ours is gone, since the tests read our structures directly.
- **sha256 hit** (section 1): ruled, slice 10 line 135.
- **Pre-existing and ruled failures** (section 6): listed, none caused by this slice.
- Disclosures: the no-extras venv was built offline from the lockfile for this run; the TS_dma_O rows `fail` on UMA by TJ's decision, not by a loosened test; no limit, window or tolerance changed; nothing pushed.
