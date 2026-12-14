---
slice: OPR.0.10.6.7
candidate_sha: 7bc2f9561ae69e5d9fcc8a45fc2c165b8c1ae50f
artifact_type: guard
verdict: CLEAR
money_evidence: seven Ir files out of the tree; both history scans find only
  those seven; suites exit 0 with the SI (5963 passed 1 skipped, no-extras 5960
  passed 4 skipped, 0 Ir or NHC skips) and without it (5888 passed 76 skipped);
  one pin moved
---

# Builder evidence: OPR.0.10.6.7 the Ir structures leave the tree

Start `8c215523159f6bcc11b8eb08f4af360fa96587a5`, build commit `9fc153a` (tree `dab2269e29f682d82dbc6539b1e4ca0825db41af`, the tree the suites
ran on). Builder evidence, not a QA verdict. CPU only for the slice's own steps: no engine run. No `src/` or `tools/` change, no change to
`build_case_graph.py`, no dependency added, no third-party code read. No coordinate is in this file. History is not rewritten; that is the lead's.
`<si>` is `$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021`, `<scratch>` the builder's scratch folder, `<ext-si>`, `<ext-si-redteam>` and
`<private>` as in the SPEC.

## 1. Inputs

`sha256sum` of the four evidence files: all equal to the SPEC's table.

| File | sha256 |
|---|---|
| `<ext-si>/evidence/proto_si_to_xyz.py` | `7c9df662f1d4d3b79654d22b287e17a0f2189ec770cc04de5728b4c7e0a01d08` |
| `<ext-si>/evidence/proto_case.py` | `722a6b589203f083eb3430a9374c6a67de8ff43e25bac4e46271a9d5ab80b59f` |
| `<ext-si>/evidence/scan_ir.py` | `aa0501aff4ee8805da6965641dd7993534a06f35a11f5d087d012623492a090f` |
| `<ext-si-redteam>/evidence/inv_scan.py` | `0356f70c6098ce9c6704ab760fec3f542c951299e93ca268c8a6b429df40fbd9` |

## 2. The seven files, outside the repository before the removal

| Under `<si>` (or scratch) | sha256 |
|---|---|
| `xyz/L1_R.xyz` | `a6120933ddf0627fc2a11be33c21e74aef9e3296d83e5770be27d6d9c7999ef3` |
| `xyz/L1_S.xyz` | `ff13bba2869fa0219e28afd68dc7c92803b7352bf1b0a388f363b9a01ce52f2d` |
| `xyz/L2_R.xyz` | `d0a424a5b564efc04b18381f098aeae45d31f63f463f05785b0c633a0ade9a51` |
| `xyz/L2_S.xyz` | `5a54dcab4f4075eae8341942b71da858c9139cb462ac1e023354f3e884182b06` |
| `local-fixtures/L1_R/start.xyz` | `98963167b0536e71b00e653653acaa077d4aa8e1fd0c8bdd63d8f3ed40c4a54d` |
| `local-fixtures/L1_R/saddle.xyz` | `fa84c612f650913c964357640065b3bf8f5359d7a654996cb2912345dd7cab2a` |
| `<scratch>/ir.graph.old.yaml` (the old committed graph) | `1cbc09f181bf369340b7d7fc5ad807ccedb2e46c17fbf9f864334368730e3531` |

## 3. Converter, graph, case

- `python3 -I tests/e2e/ir_si_to_xyz.py <published SI zip> <scratch>/conv`: exit 0, "wrote 4 files, each with its pinned sha256". `cmp` of the four
  against the repository's files before removal: identical, so their sha256s are the four `xyz/` rows above.
- `tests/e2e/build_case_graph.py` on the case: exit 0, `built`. The graph's sha256 is `cfe90e0fce9cb63a9f3c290fff946cccdeee6afb062fbb828d09bee503caef8f`.
  Loaded as YAML, it equals the old committed graph (`parsed graphs equal: True`).
- Plan digest `f8f1d8e79f7c88b9`: unchanged, pinned in `test_shipped_plan_keys_v0106.py` and passing with the SI.
- `eta-rxncat case check tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/case.yaml`: exit 0, `OK`.

## 4. Gates

Suites: `python3 <rig spec>/bin/hacf-host.py job run --job s0107-suites2 --rig eta-rxncat-hacf --ram-mb 4096 --gpu -- <scratch>/suites.sh`, exit 0.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync mypy` | 0 | 116 source files |
| `uv run --no-sync pytest -rs -p no:cacheprovider`, extras, SI folder set | 0 | 5963 passed, 1 skipped, 273 deselected; **Ir and NHC skips: 0** |
| the same under `env -u ETA_RXNCAT_SI_DIR` | 0 | 5888 passed, 76 skipped, 273 deselected |
| `UV_PROJECT_ENVIRONMENT=<scratch>/venv-noextras uv sync --frozen` | 0 | |
| `<scratch>/venv-noextras/bin/python -m pytest -rs -p no:cacheprovider`, SI folder set | 0 | 5960 passed, 4 skipped, 273 deselected; **Ir and NHC skips: 0** |
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1673 files |
| `python3 tools/publish_scrub.py` | 0 | 5222 tracked files, 0 violations |

The one skip with the extras is "torch is installed"; the four without them are absent `fairchem`. Without the SI, every Ir and NHC skip carries a
"SI not supplied" or "local fixture ... not supplied" reason. The last three rows ran on the committed tree.

## 5. Scans, run on the repository after the commit

- `python3 -I <ext-si>/evidence/scan_ir.py <repo> <private>/ref.git eae4f79`: exit 0. Fingerprint: 768 triples from 6 files, 7 known blob ids.
  1108 commits, 7548 blobs read, 289 candidate-only blobs not read. **14 hits, on 7 blobs: the seven old files** (each by blob id and by triples).
  One bulk-number run, the old graph.
- `.venv/bin/python -I <ext-si-redteam>/evidence/inv_scan.py <repo> <private>/ref.git`: exit 0. 8043 blobs, 289 candidate-only unread, 206 binary
  (171 png, 21 webp, 10 zip, 2 jpg, 2 npy), 4 with too many numbers to test. **7 blobs hold an Ir-like run: the same seven old files.** numpy printed
  one overflow warning.
- `git ls-files` lists none of the seven.
- Not covered by either scan: binaries. The 10 tracked `PRDs/*.zip` hold no member whose name matches `faiges|ir-ps|om1c00450|.xyz`; the 2 `.npy` are
  S_N2 Hessians.

## 6. The pin

One moved: the Ir row of `test_case_dump_pins.py`, `f876950ea7346f59…` to `f86f3bc6bee6f3eb…` (the case's licence text is part of the dump). No
other pin moved.

## 7. Ledger

`hyper_codegraph.py index`: `index: ok`. `hyper_ledger.py ensure-node --from-spec <this SPEC>`: exit 0; two paths added to
`eta_rxncat_species_runner` (both already under its `tests/e2e/**` glob), the paths other nodes own skipped. `hypergraph_updater.py --from-diff
8c21552 --apply --slice OPR.0.10.6.7 --json`, once: exit 0; nodes `eta_rxncat_casestudy`, `_scaffold`, `_species_runner` dirty, 9-node radius, no
lore marked stale. `unmapped`: the three mission records, the ledger itself, and untracked files.

## For the auditor to rule on

- `README.md` gained more than the SPEC's removal of "CC BY 4.0": the two SI-record DOIs are in its References. The first full run (job
  `s0107-suites`) failed one test in each of the three states, `test_references.py::test_every_cited_doi_is_in_the_readme_references`, because
  `SOURCES.md` cites them. The second run, above, is on the fixed tree.
- `test_ir_case.py`: the helper `_distance` is gone; the saddle test reads the recorded distances from `verdict.json`, and three tests that need no
  geometry run without the SI.
- The ledger still describes the Ir case as CC BY 4.0. The SPEC leaves that line to the audit.
