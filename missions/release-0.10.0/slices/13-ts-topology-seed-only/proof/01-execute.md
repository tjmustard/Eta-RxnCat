---
slice: OPR.0.10.0.13
candidate_sha: d17e834596d9841a46b19e92531529bc1abe77a6
artifact_type: guard
verdict: CONCERNING
money_evidence: TJ's topology rule built; t3/t4 GFN2 fail->pass, t1/t2/t5
  byte-equal; suites 4665/4662 exit 0; candidates await the operator, record not
  yet regenerated
---

# Execute proof: OPR.0.10.0.13 TS topology row over existing audits, seed-only TSs reported

Builder record, not a QA verdict. `Start` is `e50b534`. The code commit is `d17e834`
(`tests/e2e/five_tier.py`, `tests/unit/test_five_tier_harness.py`). Offline: no engine, no
`run_plan`, no store. No push, no tag. `<home>` is the home directory, `<tmp>` the seat's disk
scratch.

**Pending:** the eight changed candidate files await the operator's commit, and
`docs/prd/v0.10.0/ACCEPTANCE_RESULT.json` is regenerated after it (sections 5 and 6).

## 1. The change (requirements 1, 2)

The diff is `git show d17e834 -- tests/e2e/five_tier.py`:

- `TSTopologyScan(matched, mismatch, seed_only)` and `ts_topology_scan(ev)`: one pass over every TS
  node of every run. `obs_ts_topology` returns `mismatch is None and matched > 0`;
  `obs_ts_seed_only_nodes` (`ts.seed_only_nodes`) returns `seed_only` from the same scan.
- A node with no audit is seed-only when it has a unit with an ensemble and every such unit has
  `ensemble.failed_reason is None` and `[(index, source)] == [(0, "seed")]`. Otherwise the row fails.
- `_seed_only_row(tier)` adds `<tier>.ts_topology_seed_only_nodes` (op `report`, bound `None`, unit
  `count`, source "TJ replan 7: a TS node with no sample record is reported, not failed") to
  `_t3_rows` and `_t4_rows`, after the topology row.
- `rejudge(out, tier, engine)`: `assemble` -> `evaluate` -> `write_assertions` -> `write_tier_delta`.
- The topology row's id, op, bound, scope and source are unchanged; no other gate changed.
  `acceptance_record_v0100.py` is unchanged (it accepts the new row).

## 2. Tests, pins, digests (requirement 3)

| case | test in `tests/unit/test_five_tier_harness.py` |
|---|---|
| (a) | `test_topology_a_every_audit_matches_and_none_is_seed_only` |
| (b) | `test_topology_b_one_audit_that_differs_fails` |
| (c) | `test_topology_c_a_seed_only_node_is_reported_not_failed` |
| (d) | `test_topology_d_no_audit_at_all_fails_and_every_node_is_named` |
| (e) | `test_topology_e_drawn_but_unaudited_samples_fail` |
| (f) | `test_a_failed_ts_without_audits_still_fails_the_topology_row`, unchanged |
| (g) | `test_topology_g_a_failed_seed_recorded_with_its_seed_sample_fails` (added) |

`uv run --no-sync pytest tests/unit/test_five_tier_harness.py
tests/e2e/test_acceptance_record_v0100.py -q -p no:cacheprovider`: exit 0, 191 passed.

Mutation pins: `git worktree add --detach <tmp>/s13-wt e50b534`, the two changed files copied in,
then `.venv/bin/python <tmp>/s13-run/mutate.py <tmp>/s13-wt` (exit 0; each mutant runs pytest with
`PYTHONPATH=<wt>/src`, the digest test deselected). Worktree removed.

| pin | mutation | pytest exit | caught by |
|---|---|---|---|
| M1 | `checked > 0` dropped | 1 | 2 failed: (d) t3, t4 |
| M2 | every audit-less node seed-only | 1 | 4 failed: (f), (e) t3/t4, (g) |
| M3 | forming comparison skipped | 1 | 6 failed: gated row t3/t4 on both engines, (b) t3/t4 |
| M4 | companion bypasses the shared scan | 1 | 8 failed: report-row changes (4), (c) (2), (d) (2) |
| M5 | `failed_reason` test dropped (added) | 1 | 1 failed: (g) |

`ROW_FUNCTION_DIGESTS` (TJ replan 7, named in the docstring):

- `obs_ts_topology`: `e70334810c25fc673bafdbd239312c43d3d671d13411746ca73bb23774b0f090` ->
  `91222afaedfb5ef91515ee20b5c374d8eb5a2c83ee4c3d5d9344458021b52443`
- `ts_topology_scan` (new pin): `01b1ae3ed0698e22d335a6520c21387fbdff8bcae810b1fee65f071590d78d65`
- `obs_t4_ts_status` unchanged (`475d5f3a...`)

## 3. Offline re-judge (requirement 4)

Input check, on the untouched copy `<tmp>/s13-run/accroot` (copied from slice 06's accroot):
`python3 -I <tmp>/s13-run/shacheck.py <accroot> <s05 MANIFEST> <s09 MANIFEST> <s06 MANIFEST>`:
238 files matched; mismatched, unlisted and missing none. The record's 78 input hashes: 0 wrong.
`uv run --no-sync python tests/e2e/acceptance_record_v0100.py <accroot> <tmp>/s13-run/before.json`:
exit 0; `cmp` with the committed record: exit 0.

Re-judge, in a second copy kept for slice 12 (`<tmp>/s13-run/rejudged`):
`uv run --no-sync python <tmp>/s13-run/rejudge_all.py <accroot> <rejudged>`: exit 0.

| tier x engine | topology row | companion value | assertions.json | tier_delta.json |
|---|---|---|---|---|
| t1.gfn2 | - | - | byte-equal `702adb5de15f` | byte-equal `3a38fcd98475` |
| t1.uma | - | - | byte-equal `a26cec5e1c58` | byte-equal `0acb9b72500f` |
| t2.gfn2 | - | - | byte-equal `b0efe886370a` | byte-equal `69e75e7ab776` |
| t2.uma | - | - | byte-equal `97332e13445b` | byte-equal `a09ab7e225c6` |
| t3.gfn2 | fail -> pass | `{main: [TS1a_n]}` | `3f40f10268cf` -> `d7a9c35b16ac` | `0be210bd4f5e` -> `a7b19d2a1552` |
| t3.uma | pass -> pass | `{}` | `97cbc69ec5ba` -> `53ecfaacd1d4` | `005f701c9a00` -> `f4453cfe1d12` |
| t4.gfn2 | fail -> pass | `{unmapped: [TS1a_n]}` | `bb0dd7c7d25c` -> `1f2897f086dd` | `4d4aa95bb61e` -> `b66d5d218403` |
| t4.uma | pass -> pass | `{}` | `635ca5ffd93f` -> `4d64bd67d48e` | `1b3ba6ee2d13` -> `3a328c7cc53f` |
| t5.gfn2 | - | - | byte-equal `f490ab3da987` | byte-equal `8c8e97a16f83` |
| t5.uma | - | - | byte-equal `7f65325db9e2` | byte-equal `a777e1a6845d` |

No row failed in any of the ten. In t3/t4 the only other difference is the added companion row.
`summary/` and `walls.json` are byte-equal in all ten. No unexpected change.

## 4. Acceptance record preview (requirement 4)

`uv run --no-sync python tests/e2e/acceptance_record_v0100.py <rejudged> <tmp>/s13-run/after.json`:
exit 0. The diff to the committed record is only in the t3/t4 tier blocks (GFN2 status fail ->
pass, `failed_rows` emptied, `rows_by_status`), the companion rows, the t3/t4 `tier_delta` rows and
`changed_row_ids`, and the eight source shas in `inputs`. The committed record is **not** yet
regenerated.

## 5. Operator hand-off (requirement 5): commit pending

Seats are denied on `tests/candidate_outputs/`. Eight files are staged under
`<tmp>/s13-run/final/{t3,t4}.{gfn2,uma}/`; no `git rm`; `summary/` and `walls.json` unchanged. The
MANIFEST (`<tmp>/s13-run/MANIFEST.sha256`, sha256
`133fa82dbe3f92adfb61f8dceb66c6d15bf31c9d59ba91d753be78932bd5c75e`), paths under
`tests/candidate_outputs/v0.10.0/`:

```
d7a9c35b16ac226d2e69b1ea6754383ab54f11105e5c00c19d2a38cc322421d1  t3.gfn2/assertions.json
a7b19d2a1552b50d3dea7d77d57c8875e96927eeae4b19d2fbfbb2f039c6383f  t3.gfn2/tier_delta.json
53ecfaacd1d4f7cf55752e75dba56c058d44313d7be818c053982db746bdf6e7  t3.uma/assertions.json
f4453cfe1d12dd44f231db6f56b788a06fbf067477b98ea02c46616c4d4c48e8  t3.uma/tier_delta.json
1f2897f086dd762c3db5c268f7bd1ab68be2ddcd475d47ffc439a752f1dd40fa  t4.gfn2/assertions.json
b66d5d218403bed4cb49365865b833373fc2142042e575cafd4acc94f47f308f  t4.gfn2/tier_delta.json
4d64bd67d48e0172cc3392877030b4aeed6773ef9808c50cc121ad5f532d4f1a  t4.uma/assertions.json
3a328c7cc53f6fbe079656f6cec7014c0564c97e1d51697bd90cf9aca6894cdb  t4.uma/tier_delta.json
```

Copy, per `<key>` in t3.gfn2, t3.uma, t4.gfn2, t4.uma: `cp <tmp>/s13-run/final/<key>/assertions.json
<tmp>/s13-run/final/<key>/tier_delta.json tests/candidate_outputs/v0.10.0/<key>/`; then
`sha256sum --quiet -c <tmp>/s13-run/MANIFEST.sha256`, `git add` the eight paths,
`python3 tools/publish_scrub.py`, `git commit -F <tmp>/s13-run/candidates-commit.txt`.
The builder's check of the operator's commit by blob sha is recorded when it lands.

## 6. Required checks

On code `d17e834`:

| check | exit | result |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | all checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1252 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 106 source files |
| full suite, extras (numpy 2.4.6) | 0 | 4665 passed, 1 skipped, 248 deselected |
| full suite, no-extras scratch venv (numpy 2.5.5) | 0 | 4662 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` (before `d17e834`) | 0 | 3695 files, 0 violations |

Both suites ran through `hacf-host.py job run --job exec0100-13-final-<fork> --rig eta-rxncat-hacf
--ram-mb 4096 -- bash -c "<host check> && <python> -c 'print numpy' && timeout 3000 <python> -m
pytest -q -p no:cacheprovider"`. Job exits: extras 0 (08:03:45Z), no-extras 0 (08:33:10Z; it waited in
the line behind other jobs until 08:23:45Z). The
deselected tests (e2e, slow, gpu, xtb, MLIP) were not run. The scratch venv is removed.

Ledger, after the commit: `ensure-node --from-spec` exit 2 (no `node_id`; nothing changed);
`hyper_codegraph.py index` exit 0; `hypergraph_updater.py --from-diff e50b534 --apply --slice
OPR.0.10.0.13 --json` exit 0, run once. Dirty: `eta_rxncat_scaffold`, `eta_rxncat_species_runner`
(the changed paths are test files). `needs_review`: cli, integration, reporting, review, scaffold,
scheduler, selectivity, species_runner. `lore_stale_candidates` empty. `unmapped` holds this slice's
mission files, `spec/archive`, `spec/process` and the untracked files. A field note on the
failed-seed record shape is in mission NOTES.

Slice 06: its audit closed during this slice (`c8d24ee`, PASS, its own mission and slice files only;
no ledger change). Nothing was rebased.

## 7. Deviations for the auditor

1. Seed-only also requires `ensemble.failed_reason is None`. The SPEC takes a failed seed to have
   `ensemble is None`, but `ts_ensemble.py` `fail()` records an ensemble whose samples hold only the
   seed, so the SPEC's predicate alone would pass a failed seed. Test (g) and pin M5 added (lead
   agreed, 12-04 07:24Z). On the real records the result is the same.
2. Built while slice 06's audit was still running (lead notes allow it).
3. `ensure-node --from-spec` not applicable (slice `node_id` null).
4. The updater ran once, before the acceptance record regeneration.
5. Full suites ran through the host queue (lead notes), though the slice is offline.
6. Halted before the record regeneration, which follows the operator's commit.

## 8. Phase 3 block (for appending to slice 06's Phase 3 row)

#### TS topology row, re-judged (TJ, 12-04)

TJ, "Check existing, report empties (Recommended)": the row `ts_topology_records_allowed_forming`
passes when every existing `ts_sample` audit allows exactly the forming bonds, and at least one
exists; a TS with no samples is reported by name, not failed. A failed seed, or samples drawn but
unaudited, still fail. This replaces section 1's two flips; the runs were judged again offline from
the same run files.

| tier x engine | topology row before | after | seed-only TS nodes |
|---|---|---|---|
| t3.gfn2 | fail | pass | main: "TS1a_n: seed only, no sample record" |
| t4.gfn2 | fail | pass | unmapped: "TS1a_n: seed only, no sample record" |
| t3.uma | pass | pass | none |
| t4.uma | pass | pass | none |

Source: row `<tier>.ts_topology_seed_only_nodes` in the re-judged `assertions.json` of the four sets.
