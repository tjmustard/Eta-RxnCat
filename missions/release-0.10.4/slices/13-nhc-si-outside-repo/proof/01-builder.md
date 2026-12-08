---
slice: OPR.0.10.4.13
candidate_sha: f639a6258f24f48544aa2ce2e22cc9ac52b70502
artifact_type: guard
verdict: CLEAR
money_evidence: SI absent 5575 passed 49 skipped exit 0; SI present 5623 passed
  1 skipped exit 0; resolver 15 passed; skeleton rebuild byte-identical; memory
  probe inconclusive at peak (dwell 0.62 vs 0.32 ms)
---

# Builder evidence: OPR.0.10.4.13 NHC's SI is read from outside the repo; the launch memory fix

Start `20c9f53` (post-purge; lore commit `68a22c4`, ADR-0099 CANON, lies inside Start..commit). Builder evidence, not a QA verdict. Scratch: `<home>/.cache/eta-rxncat-tmp/s13/` (scripts, logs). No coordinates appear in this file.

## What changed

- `src/eta_rxncat/casestudy/si.py` (new): the one resolver. A case is external-SI iff `<case>/si.sha256` exists; listed files are read only from `$ETA_RXNCAT_SI_DIR/<case dir name>/<path>` and sha-checked; typed errors `si_not_supplied`, `si_file_missing`, `si_sha256_mismatch`, `si_manifest_invalid` (`SIDataError`; `CaseSIError` in casestudy). Case-relative paths in records are unchanged. It sits in `casestudy` (not `core`) and `run_plan.py` imports it inside a function: a top-level import is a cycle (`run_plan` -> `casestudy` -> `reporting` -> `run_plan`).
- Readers use it: `casestudy/models.py` (`read_case_xyz`, `load_case`), `casestudy/check.py` (`load_plan`), `orchestrator/run_plan.py` (`_embed`, `_embed_seeds`).
- `tests/e2e/build_case_graph.py` + the committed coordinate-free `graph/nhc.graph.skeleton.yaml`; `si.sha256` (5 files); `tests/si_data.py` (skip helpers); NHC tests skip with a named reason.
- `tools/publish_scrub.py`: `external_si_path`, `external_si_content` (never baselined; work tree and per commit).
- Docs: tutorial "Obtaining the SI", `SOURCES.md`, `POLICY.md`, `licence-inventory.md`, README, `docs/history-rewrite-2026-12-08.md`.
- Memory fix: `crest_sampler.py` launches CREST without `preexec_fn` (`stack_limited_argv`); the E2E engine probe uses `Engine.keying()` (`tutorial_runner.probe_engines`) so no UMA model is held in pytest.
- `tests/unit/test_dump_stability.py`: only `COUNTS["run_data.json"]` 27 -> 26 moved (the plan-row count the dump-stability test pins). No `case.yaml`, plan file, `CASE_DUMP_SHA256` or `PLAN_SHA256*` changed.

## Proof contract

1. **Start check**: HEAD `20c9f53` at start, post-purge history; the scan control found 58 hits in a purged structure, 0 in `case.yaml`, 0 in the skeleton.
2. **Resolver tests**: `tests/unit/casestudy/test_si_resolver.py`, 15 passed (toy case in tree vs external: equal `model_dump` and plan digest; unset, missing, altered, malformed and repeated-path errors; tracked-file guard). `test_engine_probe.py`: 3 passed; a mutant that uses `from_stage` is caught by 2 of 3.
3. **Skeleton**: derivation script sha256 `ebef8fd281bee1b9b66b850cb74d7af6a76931614362eaf3298374fcebb901b5`, exit 0 (M4 58, R2 46, TS 104 each; 0 unmatched, 0 ambiguous, 0 symbol mismatch). Fingerprint scan `scan_files.py` sha256 `3180648e9855aea9ed6be762c377b6b23311051c56092644fce4da1148e3444f` over the 36 slice files: exit 0, 0 hits (15128 fingerprint triples). The rebuilt graph's sha256 is `dbea2fd6…` (the pin), `cmp` identical; a second run reports `unchanged`. The four NHC plan digests equal their pins: the pin tests ran and passed in the SI-present suite below. Skeleton sha256 `9ed509dd026bc9b6fe30953a424f13b7e11b0112d5d00749752f9b9d9c83bd79`; `si.sha256` sha256 `8230019fcad7632cc8e180aadf84fea5df05438ee93b43e717be9b65f225af02`.
4. **Extractor (T12): CUT by the lead's ruling** (v0.10.5 backlog). Nothing was built, so there is no licence record and there are no output shas.
5. **Both full suites**, through the line (`--ram-mb 4096`, host check first, inner exits shown):
   - SI absent, `env -u ETA_RXNCAT_SI_DIR uv run --no-sync pytest -rs`: exit 0, **5575 passed, 49 skipped**, 271 deselected. 48 skips are NHC with a named reason ("SI not supplied (set ETA_RXNCAT_SI_DIR; see SOURCES.md)", or "local fixture ... not supplied" for the two UMA-fixture tests); 1 is `tests/unit/cli/test_cli.py:229` (torch is installed).
   - SI present, `ETA_RXNCAT_SI_DIR=<home>/.local/share/eta-rxncat/si`: exit 0, **5623 passed, 1 skipped** (the same torch skip), 271 deselected. 0 NHC skips; 5623 - 5575 = 48 NHC tests that skipped now run and pass.
   - `pytest tests/e2e/test_case_studies.py -m e2e --collect-only -q`: 6 tests collected, exit 0, both with the SI unset and set (the NHC ensemble row collects either way).
6. **Scrub guard tests**: `tests/unit/test_publish_scrub.py` 144 passed (4 new: path, content, baseline immunity, range). History doc: source map = the cutover `commit-map.txt`, sha256 `ae322521a88c9efeee7c1ac785056df2dad21d4183af140364fda5e7993350c3`; citation scan output (`sha_refs.py`, sha256 `759f7aa41e915ee21e593fccfdcb8b28aba71fff88407ec7ecf74662d7b0cb78`) sha256 `28d2bb1b957b233308fd277de392bba5cb8c509161998ecf70d6f012f27ba545`; generator `history_rows.py` sha256 `b0bc99a6b01ac762296d9a5c25654d572dff50ae5857d3f6765517b368190050`; 102 distinct cited rewritten commits.
7. **Memory fix**:
   - Stub `ulimit -s`: a plain child sees `8192`; a child through `stack_limited_argv` sees `unlimited` (argv `/bin/sh -c 'ulimit -s unlimited 2>/dev/null || ulimit -S -s 65536 2>/dev/null; exec "$@"'`). Stack parity with the old `preexec_fn` is a unit test.
   - **Launch-probe numbers, as measured, and they do not show the 2x removed.** Probe: a parent holding 1 GiB, 60 launches of `sleep 0.4`, run through the line. `time -v` max RSS: old 1062 MiB, new 1136 MiB. A slow sampler (full `/proc` scan, ~15 ms a pass) never caught the fork child (largest descendant 8.1 MiB in both; tree sum 1045 / 1118 MiB). A fast sampler (children of the root only, no sleep) caught it in both: old tree peak 2070 MiB (child 1032), new 2219 MiB (child 1109). The child reads parent-sized between fork/vfork and exec in both launches; the new launch has no `preexec_fn` yet is not lower at the peak. What differs is **dwell**: the child read over 100 MiB for about 0.62 ms per launch with the old launch and 0.32 ms with the new one (passes over 100 MiB / passes x seconds / 60). Both are under a millisecond. The cgroup `memory.peak` this job read (16172 MiB) is the whole session scope, not the job's, so it is not evidence either way.
   - **Bound chosen: none from the probe.** I could not reproduce a sustained 2x in this probe, so I do not claim the fix removes it. What the fix does hold is shown by unit tests: no `preexec_fn`, child RSS under 64 MiB after exec with the parent holding 256 MiB, and the engine probe holds no UMA model. A real run (a multi-GiB parent, where the fork is slower) is the only measure of the real effect; slice 06's CREST ensemble job is where to look.
   - Probe test: `tests/unit/conformers/test_crest_sampler.py`, 64 passed (stack parity, no `preexec_fn`, child RSS, unstartable binary).
   - No record or pin moved (only `COUNTS["run_data.json"]` 27 -> 26).
   - Slice 06's worktree patch hunks: `src/eta_rxncat/conformers/crest_sampler.py` (launch) and `tests/e2e/test_case_studies.py` + `tests/e2e/tutorial_runner.py` (probe).
8. **Lint**: `ruff check .` exit 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` exit 0 (1519 files formatted); `mypy` exit 0 (114 source files). The scrub is run after this file is written (see the handoff).

## Deviations for the auditor

- T12 cut (lead's ruling). The SPEC's `hacf_touches` still names `tests/e2e/si_to_xyz.py`; the file does not exist.
- `local-candidates/<path under tests/candidate_outputs/>` layout adopted as the architect wrote it, not moved.
- The device-cuda probe is a subprocess check (`_cuda_available`), since `Engine.keying()` loads no CUDA.
- The resolver is `casestudy/si.py`, not `core/si.py` (an import cycle; see above).
- `docs/prd/v0.10.4/pairing_measure/{body,common}.py` read purged NHC fixtures; they are not tests and were left alone.
- With `ETA_RXNCAT_ACCEPTANCE=1`, skips become failures; slice 06's E2E needs the SI supplied.
- Process slips: three file edits were made with inline python rather than Write/Edit before I corrected course.
- `ensure-node --from-spec`: node `eta_rxncat_casestudy` files 5 -> 6 (added `tests/si_data.py`, none lost); the other listed paths were skipped as owned by other nodes. The updater (`--from-diff 20c9f53 --apply`) ran once, exit 0, 7 nodes dirty.
