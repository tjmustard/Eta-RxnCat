---
id: OPR.0.10.4.13
slice: 13-nhc-si-outside-repo
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-08 against scaffold (hyper_scope slice create)"
created: "2026-12-08"
intent: "After cutover, make the NHC case run from a user-supplied SI directory outside the repo (ETA_RXNCAT_SI_DIR, sha256-pinned by a committed si.sha256, one resolver for case and plan files), rebuild nhc.graph.yaml deterministically from a committed coordinate-free skeleton, make every NHC-reading test skip cleanly without the SI and pass with it, guard against re-committing SI files, document how to obtain the SI, remove the two code causes of slice 06's over-budget tree peak (CREST preexec_fn fork, the in-pytest UMA probe), and write the history-rewrite sha map."
depends_on: [OPR.0.10.4.12]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_casestudy
parent: null
hacf_touches: ["src/eta_rxncat/casestudy/**", src/eta_rxncat/orchestrator/run_plan.py, src/eta_rxncat/conformers/crest_sampler.py, tests/e2e/build_case_graph.py, tests/e2e/si_to_xyz.py, tests/e2e/test_case_studies.py, "tests/e2e/data/cases/nhc-michael-wang2020/**", tests/si_data.py, "tests/unit/**", tools/publish_scrub.py, docs/tutorials/nhc-michael-wang2020.md, docs/case-studies/POLICY.md, docs/licence-inventory.md, docs/history-rewrite-2026-12-08.md, README.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [env, "-u", ETA_RXNCAT_SI_DIR, uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: NHC's SI is read from outside the repo (b′): one SI directory, the graph rebuilt from a committed skeleton, NHC tests that skip cleanly, the tutorial, and the history-rewrite map

`depends_on`: [OPR.0.10.4.12]. Node: `eta_rxncat_casestudy` (blast radius also `eta_rxncat_scheduler` through `run_plan.py`). CPU only, with no engine. Slice 06 depends on this slice.

## Intent

The NHC paper (Wang, Qu, Wei & Lan, *J. Org. Chem.* 2020, 85, 8437, DOI `10.1021/acs.joc.0c00769`) is closed. ACS allows its SI to be downloaded "for research use" only. Under TJ's Q-L1 (12-08, "c: purge history", then Plan B), its four SI structures, `graph/nhc.graph.yaml` (which holds all four SI geometries) and every geometry re-optimised from them have been removed from all history. TJ's open choice 1 was (a): "b′ rebuilds it from the user's own SI copy." NHC in v0.10.4 is (i): runs stay local, and only numeric NHC outputs are committed.

This slice makes the NHC case run from an SI copy that the user supplies outside the repo, and keeps the suite green without it:
- one documented SI directory, `ETA_RXNCAT_SI_DIR`, with every external file checked against a committed sha256 pin;
- `nhc.graph.yaml` rebuilt deterministically from that SI copy and a committed coordinate-free skeleton;
- every NHC-reading test skips with a named reason when the SI is absent, and runs and passes when it is present;
- the tutorial says how to obtain the SI, with no coordinates;
- a guard so that no external file can be committed again;
- `docs/history-rewrite-2026-12-08.md`, mapping old shas to new for the cited shas (TJ choice 4).

### When it is built: after cutover (T10)

The slice is built on the rewritten `feature/eta-rxncat-v0.10.4`, after the lead confirms the cutover (`<home>/.cache/eta-rxncat-tmp/nhc-purge/REPORT.md` §5 step 5). The reasons:
1. The "SI absent" gate is then the real state of the tree. No tracked file has to be hidden to test it.
2. The history-rewrite map needs the cutover's own commit map. The dry run's map does not cover commits made after `9cb76da`.
3. Nothing built here can re-add a purged blob to the history that the cutover has just cleaned.
4. The cost is accepted: the purged `main` already pushed fails its NHC tests in CI until v0.10.4 lands (REPORT §7, step 3.5).

**Start check (stop if any fails):**
- `git ls-files` lists none of the 39 paths in `<home>/.cache/eta-rxncat-tmp/nhc-purge/purge-paths.txt`;
- `git merge-base --is-ancestor 9e9d91cf8b774a969fb233d900db2973fe4a32d5 HEAD` exits 0;
- `git cat-file -e 21edc42e5d1351a4ba5213ce69a8b4efdd016763` fails;
- the lead's cutover note names the external directory that the purged files were moved to.

**Context the builder needs:**

- **The external directory (T9).**
  - Name: **`ETA_RXNCAT_SI_DIR`**. It follows the existing `ETA_RXNCAT_*` names for user-supplied inputs (`ETA_RXNCAT_XTB`, `ETA_RXNCAT_CREST`; ADR-0087). "SI" is the word `case.yaml`, `SOURCES.md` and POLICY.md already use.
  - Layout: `$ETA_RXNCAT_SI_DIR/<case directory name>/<path relative to the case directory>`. For example: `$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/xyz/M4.xyz` and `…/graph/nhc.graph.yaml`.
  - Because the layout mirrors the case directory, **`case.yaml` and every plan file stay byte-identical**:
    - `xyz/M4.xyz` and `graph_path: ../graph/nhc.graph.yaml` keep their meaning;
    - `CASE_DUMP_SHA256`, every `PLAN_SHA256*` pin and every recorded `plan_digest` stay valid.
- **Opt-in per case by a committed manifest.** A case is external-SI if and only if it has `<case>/si.sha256`.
  - The manifest is in `sha256sum` format: `<sha256>  <relative path>`, one line per external file.
  - For NHC it lists:
    - `xyz/M4.xyz`, `xyz/R2.xyz`, `xyz/TS5RR.xyz`, `xyz/TS5SS.xyz`, each with its `case.yaml` `sha256` (M4 `22024f20…`, R2 `ba4f37a4…`; take all four from `case.yaml`);
    - `graph/nhc.graph.yaml` at `dbea2fd68d914fb36bf21ac9bbe40d61d57cef692096882f33d8ec516157d1b4` (the pre-purge file's sha256, measured by resolve with `sha256sum` before cutover).
  - A case without `si.sha256` resolves exactly as today.
  - In an external-SI case, each listed path is read **only** from `$ETA_RXNCAT_SI_DIR/<case>/`, never from the case directory. Its sha256 is checked before use.
- **One resolver.** Every case-relative read goes through one function:
  - `load_case`'s structure files (`casestudy/models.py` ~578);
  - `run_plan.py`'s `graph_path` and `seed_xyz` (~626–677);
  - `case check` and `tests/e2e/case_ts_review.py` reach these through `load_case`.

  Failures:
  - an unset variable, a missing directory or a missing file raises a typed `CaseError` subclass. Its message names `ETA_RXNCAT_SI_DIR`, the expected path, the case's `SOURCES.md` and the DOI;
  - a sha256 mismatch raises the same type, naming the file, the expected sha and the found sha.

  Paths written into any record, dump or plan digest stay the **case-relative strings as written**. A resolved SI path never enters a record, so no home path can reach a record or the scrub.
- **The graph rebuild (T11): a CLI step, not a test fixture.**
  - `python3 tests/e2e/build_case_graph.py <case dir>` reads the committed skeleton `<case>/graph/nhc.graph.skeleton.yaml` and the four SI xyz files (each sha-checked). It writes `$ETA_RXNCAT_SI_DIR/<case>/graph/nhc.graph.yaml`.
  - It is a step the user runs once, because every NHC run and the tutorial need the graph. A test fixture would write into the user's directory without being asked.
  - It refuses (exit ≠ 0, nothing written) unless its output's sha256 equals the `si.sha256` line. If a matching file is already there, it leaves it unchanged and exits 0.
  - **The skeleton** is the old graph with every `coordinates` value removed. Each template gains its source and an explicit atom permutation: `si_source: {file: xyz/<name>.xyz, order: [...]}`, where `order[i]` is the SI row of template atom `i`.
    - TS templates are in SI order, so their `order` is the identity.
    - The minima templates are in `AddHs(SMILES)` order (SOURCES.md, "Index order"), so their `order` is that permutation.
    - Derive the skeleton once, by script, from the old graph in the external directory: exact row matching of coordinates, never printed. If a template's coordinates are not an exact permutation of its SI rows, **stop and report** to the lead, by template and with counts only.
    - The skeleton is committed. It must contain no coordinate triple: a fingerprint scan (as in `nhc-purge/scan_coords.py`, sha256 recorded) of the skeleton against the SI and the old graph must give 0 hits.
  - **Gate:** the rebuilt graph's sha256 equals `dbea2fd6…`. If byte identity cannot be reached, **stop and report** what differs, by class (formatting, ordering or values; no coordinates).
    - The lead may then rule that the four NHC plan digests (`PLAN_SHA256_V0102`/`V0104` NHC entries in `test_dump_stability.py`; `load_run_plan` inlines the graph) are the gate and the new sha is pinned.
    - Those four digests must hold in every case.
- **From the publisher's SI to the pinned xyz (T12; separable, see "The one scope call").**
  - The SI is a PDF. The four xyz files were transcribed twice by POLICY.md "Transcription" (`pdftotext -bbox` per page, mid-x split, 2.0 pt lines). Pins alone do not let anyone without TJ's files reproduce them.
  - Add `tests/e2e/si_to_xyz.py <case dir> <SI pdf>`. It implements that documented procedure for the structure blocks at the pages SOURCES.md cites (R2 S21; M4 S34–S35; TS5RR S35–S36; TS5SS S39–S40). It writes `$ETA_RXNCAT_SI_DIR/<case>/xyz/<name>.xyz`, then checks each output against `si.sha256` and refuses on a mismatch.
  - `pdftotext` (poppler-utils) is a user-installed binary called as a subprocess, never bundled or imported. **Read its licence before any code (TJ's rule, 12-07) and record the check.** POLICY.md already names it.
  - TJ's copy of the SI is in his planning directory (`<planning>/v0.10-papers/`). Run the extractor on it programmatically and print no coordinates.
  - **Byte identity with the four pins is the gate.** On a mismatch, stop and report which file differs and by how many lines (no content). The lead chooses between fixing the extractor and dropping it (in which case the tutorial gives the pins and the page ranges only).
- **NHC-reading tests (derived by resolve from the code at `9cb76da`; the dry run's suite section was a placeholder, and its purged-main run stopped at collection).**

  | File | What it reads | Change |
  |---|---|---|
  | `tests/e2e/test_case_studies.py` | `load_case` on every case at **collection** (`CASES.glob`, ~46 and ~87). Without the SI, the collection error takes down the Ru and CPA E2E too. | Mark NHC params with a skip at collection (`pytest.param(..., marks=...)`), decided from `si.sha256` and the directory without calling `load_case`. |
  | `tests/unit/casestudy/test_nhc_case.py` | `load_case` (NHC); v0.10.2 UMA `ts_review/*.xyz` (`UMA_TS_REVIEW` ~278, purged) | SI skip; purged fixtures as below. |
  | `tests/unit/casestudy/test_nhc_tutorial.py` | the tutorial blocks; `case_ts_review.load_case` | SI skip (blocks that need no SI keep running). |
  | `tests/unit/casestudy/test_case_dump_pins.py` | `load_case` per pinned case (~46) | NHC param skips. The pin and the glob equality (~40) stay. |
  | `tests/unit/casestudy/test_node_energy_compare.py` | `load_case` (NHC param ~83, and the helpers) | NHC param skips. |
  | `tests/unit/casestudy/test_plan_bonds.py` | `load_case` (NHC param ~101) | NHC param skips. |
  | `tests/unit/casestudy/test_ensemble_plans_v0104.py` | `load_case` (NHC) | NHC param skips. |
  | `tests/unit/test_dump_stability.py` | the four NHC plan digests (the graph is inlined); `COUNTS` (`run_data.json` 27 counts the purged v0.10.2 review file) | NHC digests skip without the SI. **Pre-ruled pin move: `COUNTS["run_data.json"]` 27 → 26.** No other count moves. |
  | `tests/unit/conformers/test_dedup_fallback.py` | NHC TS xyz directly (~84) | SI skip. |
  | `tests/unit/orchestrator/test_identity_check.py` | v0.10.2 UMA TS fixture xyz (~241, purged) and the SI TS xyz (~243) | SI skip; purged fixtures as below. |

  - **Purged derived fixtures.** The v0.10.2 `ts_review` xyz and `mode.json` files are gone from the repo for good. A test that needs them reads them from `$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/local-fixtures/<path under tests/fixtures/>`. These are the files moved out at cutover. The test pins each file's sha256 in the test (sha256 of the pre-purge files, measured by resolve) and skips when the file is absent:
    - `v0.10.2/nhc-michael-wang2020.gfn2/ts_review/TS5RR.t1.gfn2.m0.xyz` `3b43d03a159f4d4f7d12e5017fa563c640861c4100c93e5c84d4d4b978b0d3b0`
    - `v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5RR.t1.uma.m0.xyz` `69cb487037a2c7e21719b3f33846b08be59b065da1d78d98721054c1e0b30d7c`
    - `v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5RR.t1.gfn2_alpb_toluene.m0.xyz` `53c92eea0cad7900354f44771090d7a959866d656b26fa071461221e81b0786c`
    - `v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5SS.t1.uma.m0.xyz` `516cecf62b0d7771d3398a1917d2f164dbee55d2ea8ef77cf2d6a69bb717c9a6`
    - `v0.10.2/nhc-michael-wang2020.uma/ts_review/TS5SS.t1.gfn2_alpb_toluene.m0.xyz` `48290b3a333f89d631dacbd79403c2c3afd0b3eefe189fe6f054b65c516e428e`
    - mode files: gfn2 TS5RR `fcd61731…`; uma TS5RR (both levels) `351373eb…`; uma TS5SS (both levels) `e3c91240…`. Full values: `sha256sum` over the copies, checked against these prefixes.
  - **The derived list is a floor, not the scope.** The gate run (SI absent) lists every skip. A failure in any other NHC-reading test is fixed the same way and recorded. A failure in a non-NHC test is stop-and-report.
  - One shared helper (for example `tests/si_data.py`) gives the skip reason: `"<case>: SI not supplied (set ETA_RXNCAT_SI_DIR; see SOURCES.md)"`, or `"…: graph not built (run tests/e2e/build_case_graph.py)"` when the xyz files are present and the graph is not.
- **The v0.10.2 review bundle.** Its `index.html` and `run_data.json` are purged. `assets/` and `MANIFEST.sha256` stay (TJ choice 2), so the manifest now lists two files that are absent. No test reads that bundle (grep at `9cb76da`). Record the fact in the proof and SOURCES.md; do not edit the manifest.
- **Guards against re-committing.**
  - A unit test: no path listed in any case's `si.sha256` is tracked (`git ls-files`).
  - `tools/publish_scrub.py` refuses a tracked file whose path is listed in a `si.sha256`, or whose sha256 equals any pin in one (a renamed copy). Add a test for each refusal.
  - The scrub baseline is not raised.
- **The tutorial, `docs/tutorials/nhc-michael-wang2020.md`.** A section "Obtaining the SI" with:
  - the citation and DOI;
  - "the SI is available from the publisher for research use and is not redistributed here";
  - the steps: download; `si_to_xyz.py` (or, if T12 is dropped, the page ranges and the pins); `sha256sum -c` against `si.sha256`; `build_case_graph.py`; `export ETA_RXNCAT_SI_DIR=…`.

  No coordinates, no SI prose, no PDF file name (SR-1). The runnable blocks need the variable, and `test_nhc_tutorial.py` passes it through.
- **Docs.**
  - SOURCES.md (NHC): "the four structures and the graph are not in the repository" and the `si.sha256` pins.
  - POLICY.md "Third-party data": a source whose licence does not allow redistribution is an external-SI case. Neither its coordinates nor any geometry derived from them are committed.
  - `docs/licence-inventory.md`: the NHC row and the `pdftotext` check.
  - README: the NHC case line notes that the SI is user-supplied. Every citation stays (SR-6).
- **`docs/history-rewrite-2026-12-08.md` (TJ choice 4; T13).**
  - Build it from the **cutover's** commit map (its `filter-repo/commit-map`, named in the lead's cutover note), not the dry run's.
  - Re-run the citation scan (`nhc-purge/sha_refs.py`, sha256 recorded) over the rewritten tree's tracked files. The dry run's `sha-citations.txt` covers only up to `9cb76da`.
  - Contents:
    - one paragraph: what was removed and why, in one sentence, with no path list beyond the case and fixture directories; file contents were not rewritten, so cited shas are historical; filter-repo rewrote abbreviated shas inside commit messages;
    - the ref table (`main`, `v0.10.2`, `v0.10.3`, the v0.10.4 branch tip at cutover);
    - one row per cited old sha, as cited → its new full sha.
  - Use placeholders, not home paths (SR-1). A cited sha that is not in the map (it was never rewritten) is listed as "unchanged".

- **The memory fix (T15; TJ 12-08 15:50Z: "Fix the over-budget memory declaration … before rerunning that job").** The full analysis is in slice 06's "Memory" item. Two code causes inflate the line's tree peak (NHC 15,091 MB against 7,936 declared), and this slice removes both. CPU only.
  1. **CREST launches without `preexec_fn`.**
     - Today `crest_sampler.py` ~438–446 passes `preexec_fn=_raise_stack_limit`, which forces a full `fork()` of the multi-GB run process. Until `exec`, the child's resident pages count a second time (resolve's probe: 529 of 541 MB).
     - Set the same stack limit another way, for example a `sh -c 'ulimit -s …; exec "$@"'` wrapper at the `Popen` only, or the limit set in the parent around the spawn. The builder chooses and records why.
     - **Contract:** the child sees the same `RLIMIT_STACK` as today (unlimited, else 64 MiB or the hard limit). `build_argv`, `CREST_IMPL`, every record and every pin are unchanged.
     - **Tests:**
       - a stub `crest` that prints `ulimit -s` shows the same value before and after;
       - the launch passes no `preexec_fn`;
       - a probe like resolve's (a parent holding ≥ 256 MiB, child resident pages read during launch) shows the child well below the parent. Pick the bound from measurement and record it.
  2. **The E2E's availability probe holds no model in pytest.**
     - `tests/e2e/test_case_studies.py` (~52, ~96–98) builds each plan engine in the pytest process, and `UMADirectEngine` loads UMA in `__init__`.
     - Probe availability without keeping a model: a short subprocess that exits, or a hash-only check through the engine's keying. The builder chooses.
     - **Contract:** an unavailable engine still skips with the same reason, and an available one still runs. A test makes in-process construction of a fairchem engine during the probe fail.
  - **No heavy run here.** Slice 06's first job (the NHC rerun) measures the effect: line tree peak, time -v and cgroup `memory.peak`. Its stop rule is "over the declared 7936".
  - Slice 06's before jobs apply only these two hunks to their old-code worktree. Keep the hunks small and self-contained.

**The one scope call (flagged for the lead).** T12, the SI extractor, is the only part not strictly needed for TJ's own runs: TJ already holds the pinned files. Without it, nobody else can reproduce the NHC inputs from the publisher's SI. It is isolated as Mini-requirement 4, so it can be cut by a lead ruling without touching the rest.

## 1. The Confidence Mandate

**Score: 9/10.**
- Measured by resolve before compile, without reading any coordinate:
  - the pins (`case.yaml` sha256s; the graph's `dbea2fd6…`; the ten fixture sha256s);
  - every reader (git grep at `9cb76da`);
  - the collection failure (the dry run's purged-main suite: `test_case_studies.py` `CaseError` at collection);
  - the plan digests inlining the graph (`test_dump_stability.py` ~143–148, `run_plan.py` ~676).
- `case.yaml` and the plans do not change, so no dump, digest or record pin moves except the pre-ruled `COUNTS` line.

Residuals:
- whether the rebuilt graph and the extractor reach byte identity. Each has a stop rule and a named fallback;
- tests beyond the derived list, which the absent-SI gate run finds.

## Mini-requirements

1. **`ETA_RXNCAT_SI_DIR` and `si.sha256`:**
   - one resolver for `load_case` structures and `run_plan` `graph_path`/`seed_xyz`;
   - listed files read only from the external directory and sha-checked;
   - typed errors that name the variable, path, SOURCES.md and DOI;
   - cases without the manifest byte-identical in behaviour;
   - records keep case-relative paths.

   Tests use a synthetic external-SI toy case (a small molecule in tests' own data with its own `si.sha256`, and an external directory under `tmp_path`). The same case in the tree and external gives the same `load_case` dump and the same `load_run_plan` digest. Missing, mismatched and unset cases each raise the typed error.
2. **Graph rebuild:**
   - the committed skeleton, with 0 fingerprint hits;
   - `build_case_graph.py`, deterministic and refusing without a sha match;
   - the rebuilt graph at `dbea2fd6…` (or a stop-and-report);
   - the four NHC plan digests equal their pins with the rebuilt graph.
3. **NHC tests skip cleanly:**
   - every file in the table, plus any the absent-SI run finds, skips with the shared reason;
   - with the SI present, all of them run and pass;
   - `COUNTS["run_data.json"]` 27 → 26 (pre-ruled), and no other pin moves.
4. **(Separable, T12) `si_to_xyz.py`:** licence checked first; its four outputs on TJ's SI copy equal the pins byte for byte (or a stop-and-report).
5. **Guards:** the not-tracked test; the scrub refusal by path and by content, each tested.
6. **Docs:** the tutorial section; SOURCES.md; POLICY.md; the licence inventory; the README line.
7. **`docs/history-rewrite-2026-12-08.md`** from the cutover's commit map and a fresh citation scan.
8. **Memory (T15):**
   - CREST launched without `preexec_fn`, with the same stack limit and no record or pin change;
   - the E2E availability probe holds no model in pytest;
   - each part tested as above.

## 3. Implementation Plan (Task List)

- [ ] Start check (above). `hyper_codegraph.py index`. Set progress to `executing`.
- [ ] Resolver, manifest and typed errors; the toy-case tests.
- [ ] The skeleton (script on the external old graph, then the fingerprint scan); `build_case_graph.py`; the sha gate and the four digests.
- [ ] Skips across the table; the purged-fixture reads; `COUNTS`.
- [ ] Licence check, then `si_to_xyz.py` on TJ's SI copy (T12).
- [ ] The scrub guard and tests; docs; the history-rewrite doc.
- [ ] The memory fix (CREST launch, E2E probe) and its tests.
- [ ] Gates through the line (CPU suites, `--ram-mb 4096`):
  - the full suite with `env -u ETA_RXNCAT_SI_DIR` (every skip listed by reason);
  - the full suite with `ETA_RXNCAT_SI_DIR` set (NHC tests run; 0 NHC skips);
  - `pytest tests/e2e/test_case_studies.py -m e2e --collect-only -q` both ways (Ru and CPA collect either way; NHC is skipped or collected).
- [ ] Commit (stage named files only); the updater once; the proof; hand back to the lead.

## 4. The Negative Space (Constraints)

- **DO NOT** commit any SI coordinate, any geometry derived from one, or any file listed in a `si.sha256`. **DO NOT** print coordinates in logs, the proof or the hand-back.
- **DO NOT** change `case.yaml`, any plan file, `CASE_DUMP_SHA256` or any `PLAN_SHA256*` pin. Of the dump counts, only `COUNTS["run_data.json"]` 27 → 26 may move.
- **DO NOT** edit the v0.10.2 review `MANIFEST.sha256`, any committed candidate or fixture, an ADR, or a cited sha in any existing file.
- **DO NOT** read `tests/candidate_outputs/` or `spec/archive/`; path names via `git ls-tree` are fine.
- **DO NOT** run an engine, an E2E or anything heavy. CPU suites go through the line. No `--gpu`.
- **DO NOT** bundle or import poppler. **DO NOT** read any third-party code before its licence.
- **DO NOT** push, tag or promote. Never work on the un-rewritten history.

## Proof contract

- [ ] The start check: each command and its result.
- [ ] Resolver tests: names and results. The toy-case dump and digest equality.
- [ ] Skeleton: the derivation script's sha256 and exit; the fingerprint scan's sha256, command and 0 hits; the rebuilt graph's sha256 against `dbea2fd6…`; the four NHC plan digests against their pins.
- [ ] Extractor (T12): the licence record; the four output sha256s against the pins.
- [ ] Both full suites (absent and present): command, exit, pass/skip counts, and every skip with its reason. The two collect-only runs.
- [ ] Scrub guard tests; the history-rewrite doc's source map and citation-scan sha256s.
- [ ] Memory fix:
  - the stub's `ulimit -s` before and after;
  - the launch-probe numbers and the bound chosen;
  - the probe test;
  - a statement that no record or pin moved;
  - the two hunks' paths, for slice 06's worktree patch.
- [ ] ruff check, the ruff format oracle, mypy, and the scrub, each with its command and exit.

## Source material

- `<home>/.cache/eta-rxncat-tmp/nhc-purge/REPORT.md` (§1 scope, §5 cutover, §8 choices), `purge-paths.txt`, `sha_refs.py`, `scan_coords.py`; the SI licence audit (`si-licence-audit-report.md`).
- `tests/e2e/data/cases/nhc-michael-wang2020/{case.yaml,SOURCES.md}`; `docs/case-studies/POLICY.md` "Transcription" and "Third-party data".
- `src/eta_rxncat/casestudy/models.py` (`load_case`), `src/eta_rxncat/orchestrator/run_plan.py` (~626–677); `tests/unit/test_dump_stability.py`; the files in the table.
- ADR-0099 (PROPOSED 12-08 by resolve: the SI outside the repo; it amends ADR-0090), ADR-0087 (the user-supplied-binary precedent).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.12 (the last audited slice on the branch). The lead's cutover of the working repo to the rewritten history is a precondition, not a slice.
- Slice 06 (OPR.0.10.4.6) depends on this slice.
