---
slice: OPR.0.10.0.10
candidate_sha: 2f046ee
artifact_type: guard
verdict: CLEAR
money_evidence: CREST options, runner, cache built; real-binary E2E 3 passed
  uncapped and capped; both suites 1 failed (pre-existing 8fb5f8a scrub hit,
  fixed 0b02254; that file 140 passed)
---

# Execute proof: OPR.0.10.0.10 CREST provisioning, options and cache

Builder record, not a QA verdict. `Start` is `c846569`. The code commit is `2f046ee`. Audit 13's
`8fb5f8a` and its scrub fix `0b02254` fall inside `c846569..`; neither is this slice. No push, no tag.
`<home>` is the home directory, `<tmp>` the seat's disk scratch.

## 1. Options (requirement 1)

`sampler: crest` and `crest_method` (default `gfnff`), `crest_method` in `_TS_ADDED_KEYS`,
`_check_sampler` as a `match` with `openconf_option_with_etkdg`, `openconf_option_with_crest`,
`crest_option_without_crest`; `ts_crest_settings(options, metal)`. Tests:
`tests/unit/conformers/test_crest_options.py`. `tests/unit/test_dump_stability.py` is unchanged and
green in both suites: no pinned `plan_sha256` moved, committed records re-dump byte-equal.

## 2. Binary, writer, parser, runner (requirements 2, 3, 4)

`src/eta_rxncat/conformers/crest_sampler.py`; `CrestUnavailableError` in `engines/errors.py`.
Tests on a stand-in binary, `tests/unit/conformers/test_crest_sampler.py` (55 passed at `2f046ee`):
resolution order, the three codes, version and hash once per process, longest-prefix tmpfs refusal,
atoms lines (single range, single atom, contiguous mobile list, the probe's proline_N file byte for
byte), parser codes and element order, the three recorded blocks, argv/environment/inputs, the
memory-scope prefix, the raised stack limit, `exit_3`/`no_output`/`atom_order_changed`/`parse`,
temp dir removed after every test, process-group kill of a forked child on timeout.

Install (seat command): tarball sha256 `8e5bd18b...e9554d` matched, `tar -xJf` into
`<home>/.local/share/eta-rxncat/crest/3.0.2/`, binary `crest/crest` sha256 `201db794...5f2142`
matched; `crest --version` printed 3.0.2, commit af7eb99, exit 0. That `--version` call ran outside
the host line (no search). Nothing under the repository holds the binary.

## 3. StageKind and the amended pin (requirement 5)

`ts_conformer_search` appended; `EngineTag` untouched. `test_ts_opt_stage_kind` now asserts
`kinds[-2:] == ("ts_opt", "ts_conformer_search")` and the seven-kind set. Old body (from `c846569`)
and new body run against Literal variants (`<tmp>/s10/mutate_kinds.py`, exit 0, no file edited):

| Literal | old test | new test |
|---|---|---|
| Start (six kinds) | pass | FAIL |
| appended (built) | FAIL | pass |
| new kind removed | pass | FAIL |
| new kind first | FAIL | FAIL |
| new kind before `ts_opt` | FAIL | FAIL |

## 4. Cache (requirement 6)

`_CrestSearch` and `CrestBlock` in `orchestrator/ts_ensemble.py`.
`tests/unit/orchestrator/test_crest_cache.py`: a miss runs 1 search and stores; the second call hits
with 0; changed frozen set, method, binary sha256, `crest.impl` each miss (2 searches); changed
threads, timeout and cap hit (1 search); `exit_3`, `timeout`, `no_output`, `atom_order_changed`,
`parse` store nothing and the next call searches again; a hit with no binary is refused.

## 5. Fixtures (requirement 7)

Five files copied with `cp` from `<home>/.cache/eta-rxncat-tmp/crest-probe/`. `sha256sum` of the
copies equals `sha256sum` of the probe files and the SPEC's prefixes (`eb12b918`, `cb14c544`,
`641a85b5`, `639e2605`, `4ec7f3dc`); the full digests are in `tests/data/crest/SOURCES.md`, and a
unit test holds each file to it. No dma_O file. Nothing from `tests/candidate_outputs/`.

## 6. Real binary, acceptance trap, L-10 (requirement 8)

Trap: `ETA_RXNCAT_ACCEPTANCE=1 env -u ETA_RXNCAT_CREST uv run --no-sync pytest -m crest
tests/e2e/test_crest_stage.py -q`: 3 errors "ETA_RXNCAT_CREST is not set", exit 1.

Host line (`<tmp>/s10/crest_chain.sh`):
`hacf-host.py job run --job s10-crest-e2e-<cap> --rig eta-rxncat-hacf --ram-mb 4096 -- bash
<tmp>/s10/crest_slot.sh <cap>`. The slot runs the host check first, then, with
`ETA_RXNCAT_ACCEPTANCE=1`, `systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 timeout
1800 uv run --no-sync pytest -m crest tests/e2e/test_crest_stage.py -v -s`.

| job | job exit | result |
|---|---|---|
| first try, cap none | 1 | 2 passed, 1 failed: my extra probe (below) |
| `s10-crest-e2e-none` | 0 | 3 passed; MemAvailable 21051 MB, hostcheck ok |
| `s10-crest-e2e-2048` | 0 | 3 passed; argv carries `MemoryMax=2048M`; MemAvailable 21165 MB, ok |

The first failure was not a SPEC test: with one *mobile* hydrogen CREST exits 1 (`cregen`, no
rotamer file). The probe now fixes one atom (`$fix atoms: 8,8`) and passes. It was not a timeout,
cap kill or OOM, so I fixed it and resubmitted.

After the capped run the slot also ran `<tmp>/s10/capkill.py` (stand-in, cap 512 MB, timeout 3 s):
code `timeout`, forked child `gone`, exit 0.

Counts (reported, never pinned): `_CrestSearch` on proline_N, `-T 8`, miss then hit: 67 conformers
(first try), 19 (uncapped), 59 (capped), walls 10.8, 11.8, 7.7 s.

**L-10:** two GFN-FF runs at `-T 1` are **not** identical: 52/52 conformers (first try), 37/22
(uncapped), 49/50 (capped), `identical=False` each time. Caching stands.

**Host check change (M-2):** `<tmp>/s10/hostcheck.py` (outside the repository) counts a `crest`
process with etime >= 30 s as a heavy engine and refuses, like `xtb`.

## 7. Licence (requirement 9)

One row in `docs/licence-inventory.md`. Texts read at source (curl, `<tmp>/s10/lic/`):

- GCC 12.3.0 `COPYING.RUNTIME` (gcc-mirror, tag `releases/gcc-12.3.0`, sha256 `9d6b43ce...f74`),
  section 1: "You have permission to propagate a work of Target Code formed by combining the Runtime
  Library with Independent Modules, even if such propagation would otherwise violate the terms of
  GPLv3, provided that all Target Code was generated by Eligible Compilation Processes. You may then
  convey such a combination under terms of your choice, consistent with the licensing of the
  Independent Modules." It governs propagation only. `libgfortran.h` and `omp.h.in` at the same tag
  carry the notice naming this exception. GPL-3.0 (probe `ref-gpl3.txt`): "This License explicitly
  affirms your unlimited permission to run the unmodified Program."
- glibc `COPYING.LIB` (sourceware, tag `glibc-2.35`, sha256 `dc626520...551`), LGPL-2.1 section 0:
  "Activities other than copying, distribution and modification are not covered by this License;
  they are outside its scope. The act of running a program using the Library is not restricted".
  Section 6 (distributing a linked work) is a distribution condition. `libio/stdio.h` carries
  "version 2.1 of the License, or (at your option) any later version".

The binary's strings name `GCC: (Ubuntu 12.3.0-1ubuntu1~22.04) 12.3.0`. The glibc version is not
printed in it; 2.35 (Ubuntu 22.04's) was read on that basis. **No restriction on running the binary
as a separate process.** `tools/licence_gate.py` unchanged. `tests/unit/test_package.py::
test_crest_is_never_imported_or_vendored` added.

## 8. Oracles and suites

| check | command | result |
|---|---|---|
| lint | `uv run --no-sync ruff check .` | exit 0 |
| format | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | exit 0 |
| types | `uv run --no-sync mypy` | exit 0, 107 files |
| suite, extras (numpy 2.4.6) | host job `exec0100-10-final-extras`, `.venv`, `--ram-mb 4096` | **exit 1**: 1 failed, 4746 passed, 1 skipped, 251 deselected |
| suite, no extras (numpy 2.5.5) | host job `exec0100-10-final-noextras`, scratch venv | **exit 1**: 1 failed, 4743 passed, 4 skipped, 251 deselected |
| the one failure, after `0b02254` | `uv run --no-sync pytest -q -p no:cacheprovider tests/unit/test_publish_scrub.py` | exit 0, 140 passed |
| scrub | `python3 tools/publish_scrub.py` | exit 0, 0 violations |

The one failure in both suites was `test_real_tree_passes_check`, **pre-existing at `8fb5f8a`** (a
queue row id in slice 13's `proof/03-qa.md`), fixed by the auditor in `0b02254`. By the lead's
instruction the full suites were not rerun for it.

One edit to a test file came after the full suites: the suites ran while the new files were
untracked, and the scrub only reads tracked files. After `git add` it flagged my made-up home path in
the mount-table test data (`home_path` 2). I renamed it to `/mnt/...`, then reran
`test_crest_sampler.py` (55 passed), ruff, format, mypy and the scrub; the full suites were not rerun.

## 9. Ledger and progress

- `hyper_codegraph.py index` at the start: ok; `--if-stale` after the commit: re-indexed, exit 0.
- `ensure-node --from-spec` exit 2 (no `node_id` in the SPEC). New node `eta_rxncat_crest_sampler`
  registered with `ensure-node --id ... --dimension Module --files ... --depends-on
  eta_rxncat_core,eta_rxncat_engines --spec-refs OPR.0.10.0.10 --allow-shared`, exit 0 (paths shared
  with conformers, species_runner and core globs); `validate` ok.
- `hypergraph_updater.py --from-diff c846569 --apply --slice OPR.0.10.0.10 --json` exit 0, once, on
  top of audit 13's ledger. Dirty: cli, conformers, core, crest_sampler, engines, hw_probe, scaffold,
  selectivity, species_runner, store. Radius adds energetic_span, enumerator, integration, mapping,
  openconf_sampler, optimize, reporting, review, scheduler, thermo, topology_audit. `unmapped`: mission
  files, spec/archive, spec/process and untracked files outside this slice; no file of `2f046ee`.
  No lore stale candidate.
- L-6, `hyper_ledger.py impact --files <the 23 files of 2f046ee>` exit 0: nodes cli, conformers, core,
  crest_sampler, engines, scaffold, selectivity, species_runner; unmapped none.
- `progress --event executing`, then `executed`: exit 0. Five field notes in the mission `NOTES.md`.

## Deviations and findings for the audit

1. **`sampler: crest` is not safe to run until slice 11.** The plan binds, and `search_ts_samples`
   (not edited: "DO NOT wire") then runs the ETKDG starts and reports `sampler_used: crest`. Slice 11
   must replace that branch.
2. The runner uses `subprocess.Popen` + `wait`, not `subprocess.run`: `run` kills only the child on
   timeout and gives no pid for `killpg`. Same `shell=False`, `start_new_session=True`. The group is
   also swept after a normal exit.
3. A signal death is coded `exit_<128+n>` (the closed code set has no signal code).
4. The cache payload also records `timeout_s` and `memory_max_mb` beside `threads` (requirement 4).
5. The environment sets only `OMP_NUM_THREADS` and `OMP_STACKSIZE`, as the SPEC says; the probe also
   set `OPENBLAS_NUM_THREADS=1` and `MKL_NUM_THREADS=1`.
6. The memory cap's `systemd-run --user --scope` is a sibling scope, so a capped CREST leaves the
   outer job's `MemoryMax` scope. Relevant to T31 and slice 12's `--ram-mb`.
7. The E2E keys its rows with an `rdkit_ff` recipe (the engine is never evaluated), so it needs no
   UMA weights; it carries two tests beyond the SPEC's (L-10 and the one-atom list).
8. The codebase-orientation sub-agent of `/hyper-execute` step 4 was not used; I read the files.
