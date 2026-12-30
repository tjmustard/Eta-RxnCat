---
slice: OPR.0.10.7.10
candidate_sha: 676949f
artifact_type: guard
verdict: PASS
money_evidence: "full suite 6407 passed exit 0 (worktree 676949f); end check 0 hits over 4693 files; 242 FILES.csv rows accounted (216 gone, 23 new contents, 3 rows removed); 212 withdrawn entries; scrub refuses removed paths and contents; plants found; mypy 0"
---

# Slice 10 (OPR.0.10.7.10): the rest leaves, the guards are complete, the end check runs

Start `1cb844b`. Code commit `676949f` (104 files removed, 17 changed or added; no `src/` change; nothing pushed). HACF v0.6.18. Every pytest and mypy run was a host-line job (`hacf-host.py job run --job s0107-10-<label> --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash -c "<host check> && ..."`), CPU only, scratch `<scratch>/s10/`, suites in a worktree at `676949f`. No coordinate is printed here; the three text files were edited by line number.

## 1. The account of FILES.csv (`<planning>`, 242 rows = 238 plus Paton's four)

| State at `676949f` | Rows |
|---|---|
| Gone (path no longer tracked) | 216: 108 removed by slices 06 to 09, 104 by this slice, Paton's 4 earlier |
| New contents at the same path | 23: 14 Tier 1 to 4 plans, 3 Tier 5 plans, 3 `tests/data/crest` inputs, 3 case-study plans |
| Rows removed, file stays | 3: `excluded-samples.xyz.txt` (298 atom rows), 16-ci-green SPEC (2 triples), 09-graft SPEC (the 6-row table); each has one note line |
| Total | 242 |

This slice removed 104: 23 xyz (`e2e5` 14, `e2e9` 9), 78 under `tests/fixtures/v0.10.0/` (incl. FILES.csv line 135, the `TS_proline_N` m1 file), 3 unit data files. Script `s10_files_state.py` (paths and blob ids only).

## 2. `withdrawn.sha256`

212 entries added (Liu DOI 10.1021/ja408437u: 160 lines, 114 distinct sha256; Cheong DOI 10.1021/ja0464746: 52 lines, 50 distinct), sha256 from the commit before each removal. 108 come from slices 06 to 09, 104 from this slice. `tests/data/ts_h_relabel/SOURCES.md` was removed in slice 06 and holds no structure, so it is not listed. Not listed: the 17 plans, the three crest inputs, the three case-study plans. `WITHDRAWN` in `test_publish_scrub.py` has the two new groups. No staying file has a listed content: scrub exit 0 on `676949f` (4693 files, 0 violations).

## 3. Section 1a, the six unit data files

| File | Route |
|---|---|
| `formulas/plans/gfn2.plan.json`, `minimal/plans/gfn2.plan.json` | copy of `tests/fixtures/v0.10.7/t4.gfn2/runs/pruned/plan.json` (sha256 `34a91ef7…`), indent 1, sorted keys, newline; both sha256 `68fc551c…` |
| `formulas/plans/uma.plan.json` | copy of `t4.uma/runs/pruned/plan.json` (sha256 `4f55d9f8…`) plus the `gfn2_x` level (our GFN2 level under that id) and `refine_levels: [{kind: single_point, level_id: gfn2_x}]`; sha256 `7abb84c6…` |
| `v070_member1_start.xyz`, `v070_sample6_start.xyz` | removed; `test_ts_fallback_seed_checks.py` reads `tests/fixtures/v0.10.7/structures/TS1a_n.start1.relaxed_start.xyz`; topology = its perceived bonds plus (1, 2), (3, 5); sample 6 built in the test (H16 placed 0.438 Å from diene C4), docstring says it is made |
| `v090_toy_run_data.json` | removed; `tests/data/old_format/v0.9.0/synthetic_v090_run_data.json` from `make_synthetic.py` (`run_data_plain`, validated against `RunData`, `provenance.eta_version` 0.9.0, no `case`); `COMMITTED` in `test_case_section.py` reads it |

The facts about our plans match the plan: node ids, levels, forming bonds and atom counts equal the originals'; only atom order of `downstream_exo_minor` and the alignment RMSD differ (read by a shape comparison that prints no value). Readers before and after: `casestudy` unit tests, `test_case_cli` and `test_case_section`, `test_old_numbers`, `test_ts_fallback_seed_checks` all pass (948 in the targeted job).

**R30 list.** Clash pair (4, 21) to (4, 16): the ethyl hydrogen no longer exists, our start has 18 atoms (old 24), the carbon stays 4. Distance 0.438 Å and ratio 0.409 kept; `abs=0.001`, `SEED_CLASH_FACTOR` and every limit, window and tolerance unmoved. `COUNTS` in `test_dump_stability.py`: `plan.json` 66 to 33 (33 v0.10.0 plans left), `run_data.json` 8 to 7 (1 left); `scheduler_run.json` 120 and `summary.json` 41 unmoved. The `make_synthetic.py` file list gains one file (4 to 5). No other pin moved; no promoted fixture was re-taken.

**Two coverage losses.** (a) The sample-6 clash was made by eta's sampler; it is now built by hand. (b) The v0.9.0 `run_data` example is invented, as the v0.6.0 and v0.7.0 ones became in slice 06.

## 4. The guard and the end check

Private guard `own_structures_guard.py` (sha256 `7405cc5e…`, unchanged), always `--whole-tree`. Fingerprints: Liu 179 files, 132 ids, 71,697 atom rows; Cheong 59, 56, 56,623; Paton 4, 4, 220; CPA 36, 31, 136,937; 23 paper files for distances (all four as fixed in slice 03).

- **End check** `tree <repo> --whole-tree 676949f`: exit 0, 4693 files, 0 unexpected hits, id 0, atoms 0, distances 0. With the path rule on it lists 26 path hits (Liu 19, Cheong 7), all at paths that stay with new contents (14+3 plans, 3 crest, 3 case-study plans, 3 text files). With the path rule off for the three families (`nopath.py`, content only): exit 0, 0 hits, including no hit at the three case-study plan paths.
- **History**: Start `1cb844b`: 4796 files, path hits Cheong 48, Liu 82, distances 23, id 0, atoms 0, 0 unexpected. `main` (`2b83003`) and all 17 tags: 0 unexpected hits (hits are FILES.csv or CPA paths, withdrawn files only). Exit 0, 14.6 s.
- **Planted** (scratch repo, `--fingerprint-repo`): Liu, Cheong, Paton and CPA each as a renamed copy (id), with another comment line (atoms), and for Liu and Cheong turned and moved (distances only). 14 unexpected hits, exit 1, every planted file found.
- **Scrub refusals** (throwaway worktree at `676949f`): the Liu, Cheong and Paton removed paths with other bytes each give `external_si_path`; their removed bytes under a new name each give `external_si_content`; the clean worktree exits 0.

For the pre-push script (lead): `python3 <planning>/v0.10.7-s03-guard/own_structures_guard.py tree <repo> --whole-tree <ref>`; exit 0 clean, 1 a hit, 2 counts not fixed.

## 5. The rewrite list (private, `<planning>/v0.10.7-rewrite/`)

`REWRITE_LIST.tsv` 1,560 entries, rebuilt on `676949f` with the same result as on Start: Liu 179, Cheong 59, Paton 4 and CPA 37 by content (blob ids of every version, late versions of staying plans left out; the 09-graft SPEC's four late versions kept, each holds the table); 1,010 candidate paths and CPA's 109 by path; 161 screenshots by path; `spec/archive/**` once. `NOT_ON_LIST.tsv`: the five `v0.3.0` candidates, with the reason. **Counts that differ, for the lead:** slice 01 removed 1,013 non-CPA candidates; minus the five and plus Paton's two (removed 12-14) is 1,010, the draft's number. Screenshots: 161 paths and 182 versions here, the plan said 162 and 171. `spec/archive/` has 32 paths in history. No rewrite was run.

## 6. Suites and gates (worktree `676949f`, same tree as the commit)

| Command | Exit | Result |
|---|---|---|
| targeted `pytest` (948 tests: fallback seed checks, case section, old numbers, scrub, dump stability, seed check models, export, casestudy, case CLI) | 0 | 948 passed, 59 s |
| full `pytest -p no:cacheprovider` with `ETA_RXNCAT_XTB`, `ETA_RXNCAT_SI_DIR` | 0 | 6407 passed, 1 skipped, 259 deselected, 17 min 56 s, 2.8 GB peak |
| `ruff check .` | 0 | clean |
| `ruff format --check .` with the two excludes | 0 | 1809 formatted |
| `hyper_lore.py validate` | 0 | ok |
| `publish_scrub.py` | 0 | 4693 files, 0 violations |
| `mypy` (host line, worktree) | 0 | Success: no issues found in 118 source files |

Not run: the no-extras and no-SI suites (the no-extras venv needs re-pointing, a known backlog item); the SI-free state is covered by the scrub and by the audit's own run.

## 7. Ledger

Run on top of 45ddb41 (slice 09's apply-review at 5ae6998), after the lead's word, once. `hyper_codegraph.py index` exit 0. `hyper_ledger.py ensure-node --from-spec` for `eta_rxncat_scaffold`: written; the node's `files` went from 53 to 56 entries, none lost; it skipped four paths owned by other nodes (`tests/unit/casestudy/data/README.md` by `eta_rxncat_casestudy`, the two `v070_*_start.xyz` by `eta_rxncat_species_runner`, `v090_toy_run_data.json` by `eta_rxncat_review`; the last three are removed files). `hypergraph_updater.py --from-diff 1cb844b --apply --slice OPR.0.10.7.10 --json`, exit 0: dirty `casestudy`, `core`, `review`, `scaffold`, `selectivity`, `species_runner`; 21 nodes in the radius; `unmapped` 211 (spec/archive, spec/process, missions files, `.claude` backups, the ledger itself); no stale lore. The diff from Start includes slice 09's fix commits (3cd081c, ea1810a) and its audit commits. `publish_scrub.py` rerun after this proof: exit 0, 4694 files, 0 violations.
