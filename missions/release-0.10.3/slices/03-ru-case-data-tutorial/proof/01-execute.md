---
slice: OPR.0.10.3.3
candidate_sha: 16ca0dc37bad93400f2fa07490de71632b95a2fd
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: both numpy forks exit 0; no engine; CPA
  and NHC PM.json byte-equal; mutations caught"
---

# Slice 03 builder evidence (not a QA verdict)

Code commit `16ca0dc`, Start `3a1c69d`. CPU only: no engine was run. `<scratch>` is the builder's
scratch directory under `<home>`. No file under `src/` changed.

## Proof contract

- **Transcription.** Own column-aware procedure, run without reading resolve's files. All three XYZ
  equal the mission pins on the first run: int4atrans `0001cc22...6429c`, TS_trans
  `f325eca0...5469`, TS_cis `b4cea609...4f54` (full values in `test_ru_case.py`). Every quote's
  sha256 equals the mission's. Extraction notes reproduced: the split double dagger, the Table S3
  rows cut at the page mid-x.
- **Plans.** `bind_plan` binds both. Pins in `test_dump_stability.py`: uma `1bb0112b4797d587`,
  gfn2 `52f8c79c99864814`.
- **PM tool.** CPA and NHC re-derive byte-equal from their original arguments, source records
  unchanged: CPA output = committed `c700da16ccf045c579f138a059aa849b8ff4f0bd3fdd266ba3c4b4410e5e8c79`
  (15 sources); NHC `cd0fe09836f1de9c859babad28fc914c61cf8a9977330d7a38c6ad379b7f1098` (9 sources).
  Shown with the released tool before the change and again on the committed tool. Script
  `<scratch>/s03/pm_rederive.py <outdir>`, exit 0; it writes each source sha256 list.
  Synthetic-fixture tests are in `test_derive_case_pm.py`.
- **Ru `PM.json`** (sha256 `337a0928...e2fc6`): K1 [8.5826], K2 [18.4891, 15.9075], window
  [14.4, 20.0], K5 [6.9023]; TS_cis has no PM2 (`ts_search_failed:max_steps`).
- **`case check`**: `OK`, exit 0, every row `unconfirmed`; asserted in `test_ru_case.py`.
- **`test_ru_tutorial.py`**: 4 passed. A `perceived_graph` minimum, `node_energies` for all three
  nodes, K5 equal to the E difference.
- **References and licence.** Seven entries added to README `### References`; the Martinez entry
  moved out of "Planned case studies", which is now empty and removed. `test_references.py` passes.
  Crossref `license` for 10.1021/acs.jpca.1c09336 (read 2026-12-05): content-version
  "unspecified", CC BY 4.0; the article PDF's first-page link annotation goes to the same URL; the
  extracted text names no licence.
- **Early row body:** `<home>/.cache/eta-rxncat-tmp/s03/early-row.md`.

## The PM command, as run

Sources: the seven `*/part1/result.json` of the 2026-12-02 precompute for this case.

```
python3 tests/e2e/derive_case_pm.py ru-metathesis-martinez2022 <7 result.json> \
  --out docs/prd/v0.10.3/measurements/PM.json --alias 4atrans=int4atrans \
  --structures int4atrans,TS_trans,TS_cis --basis K1=TS_cis:TS_trans --gate K1=sign \
  --basis K2=TS_trans:int4atrans --gate K2=window --basis-e K5=TS_cis:TS_trans \
  --distances C1-C94,C1-C95,Ru0-C94,Ru0-C95,Ru0-S73,N75-H79,Ru0-H79 \
  --pm2-label "standalone P-RFO (precompute runner, eta e946532)" \
  --projection 'd{X}_dagger=TS_trans:int4atrans' --projection 'dd{X}_cis_vs_trans=TS_cis:TS_trans' \
  --solvation dE_dagger=TS_trans:int4atrans --solvation ddE_cis_vs_trans=TS_cis:TS_trans
```

## Mutation checks (builder; the auditor repeats its own)

Detached worktree with the changed test and tool files copied in; main `.venv` python,
`PYTHONPATH=<wt>/src`, the imported package checked to be the worktree's; unmutated 35 passed,
exit 0. Script `<scratch>/s03/mutate.sh`, run through the host line. Worktree removed.

| Mutation | Result |
|---|---|
| `min_overlap` drops `if binding.node_id == node_id` (lead ruling, slice 02 audit gap H1c) | 1 failed |
| alias: colliding ids accepted | 2 failed |
| alias: the record's own names not kept | 1 failed |

## Oracle, suites, scrub

On the staged tree that became `16ca0dc`: `uv run --no-sync ruff check .` 0;
`uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`
0 (1409 files); `uv run --no-sync mypy` 0 (112 files); `python3 tools/publish_scrub.py` 0
(4420 files, 0 violations).

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <job> \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> || exit 3; cd <repo> && <command>'
```

| Job | Command | job exit | Result |
|---|---|---|---|
| v0103-s03-suite (14:07Z-14:25Z, waited on the lock) | `timeout 3000 uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | 5292 passed, 1 skipped, 257 deselected |
| v0103-s03-suite-none (14:25Z-14:36Z) | `<scratch>/s03/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5289 passed, 4 skipped, 257 deselected |

Targeted runs while iterating (all in the host line): `v0103-s03-pm` exit 1 (my alias test's
assertion), `v0103-s03-case` exit 1 and `v0103-s03-case2` exit 1 (my new tests' own errors),
`v0103-s03-tut` exit 1 (same), `v0103-s03-tut2` exit 0, `v0103-s03-mut` (mutations, above). Each
failure was in a new test and is fixed in the committed tree, which both full suites ran.

## Ledger

- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0, `eta_rxncat_casestudy: no change`
  (globs and files owned by other nodes skipped).
- `hyper_codegraph.py index --if-stale`: exit 0, `3a1c69d2a005 -> 16ca0dc37bad`.
- `hypergraph_updater.py --from-diff 3a1c69d --apply --slice OPR.0.10.3.3 --json`: exit 0, run
  once. Dirty: `eta_rxncat_casestudy`, `_core`, `_scaffold`, `_species_runner`. Radius: 21 nodes.
  `unmapped`: the mission record files and untracked files already in the work tree.
  `lore_stale_candidates`: empty.

## For the auditor to rule on

1. `--alias <record_id>=<case_id>` in `derive_case_pm.py` (lead ruling 12-05 13:24Z): the records
   call the minimum `4atrans`. `PM.json` records the map; each renamed source also keeps
   `record_names`, which the tool uses to find the PM2 geometry file beside the record.
2. The Ru command passes `--projection` and `--solvation`, which mission R9's command omits (lead
   ruling 12-05 13:24Z). Without them the tool falls back to the CPA names.
3. The PM1-only sign basis is automatic for a sign gate when a structure has no converged PM2; it
   has no flag of its own, since R9's command has none. A window entry still refuses. The new
   output keys appear only when used.
4. One `CASE_DUMP_SHA256` entry added (lead ruling 12-05 13:25Z). The line carries `# noqa: E501`
   so the diff stays one line. Slice 04 moves it when it writes confirmations.
5. `test_dump_stability.py`: besides the new `PLAN_SHA256_V0103`, the repeated union of the later
   pin dicts became one name, `LATER_PLAN_SHA256`. No pinned value changed.
6. `case.yaml` and `graph/ru.graph.yaml` were generated by scratch scripts
   (`<scratch>/s03/make_case.py`, `make_graph.py`) from the transcribed XYZ and quotes, and the XYZ
   by the transcription script, not typed with the edit tools as the lead's notes ask for file edits.
7. Added test beyond the SPEC: two TS nodes sharing a template id keep their own thresholds
   (lead ruling, slice 02 audit gap H1c). No `src/` change.
8. Licence dates: the inventory row says read 2026-12-04 (R13's date) and checked again
   2026-12-05; `case.yaml` and SOURCES carry 2026-12-05.
