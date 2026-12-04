---
id: OPR.0.10.0.10
slice: 10-crest-provisioning-options-cache
mission: release-0.10.0
status: active
stage: wip
verified: "2026-12-04 against scaffold (hyper_scope slice create)"
created: "2026-12-04"
intent: "Add sampler: crest with its one key crest_method, dump-stable and validated per sampler; a user-provisioned, version-checked, licence-read CREST 3.0.2 runner with a two-item atoms writer, process-group timeout, memory cap and on-disk scratch; and the raw ts_conformer_search cache keyed under the TS engine's own stage, with fixtures as mechanism inputs and a CPU crest E2E."
depends_on: [OPR.0.10.0.3, OPR.0.10.0.9, OPR.0.10.0.6]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: null
parent: null
hacf_touches: [src/eta_rxncat/conformers/crest_sampler.py, src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/conformers/__init__.py, src/eta_rxncat/core/selectivity_models.py, src/eta_rxncat/core/models.py, src/eta_rxncat/engines/errors.py, src/eta_rxncat/orchestrator/ts_ensemble.py, pyproject.toml, tests/conftest.py, "tests/unit/**", "tests/data/crest/**", tests/e2e/test_crest_stage.py, docs/licence-inventory.md, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: [ADR-0016, ADR-0021, ADR-0022, ADR-0038, ADR-0045]
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: CREST provisioning, options and cache

## Intent

Make CREST 3.0.2 available to eta as an opt-in TS sampler's engine room, without wiring it into the
ensemble yet: the `sampler: crest` value and its one key `crest_method`, dump-stable; the
user-provisioned, version-checked, licence-read external binary with a safe runner (input writer that
dodges the v3.0.2 parser crash, process-group timeout, memory cap, on-disk scratch); and the
`ts_conformer_search` cache that makes a stochastic search replayable (mission R24, R25, R26; T22–T24,
T27–T31; G7; TJ CREST Q1 A, Q4 A, Q5 A; lead CREST-Q4, R6-H2, R6-H3, R6-M6; red team H-3, L-1, L-2, L-4,
L-6, L-8, L-9, L-10, L-11). Slice 11 wires it; slice 12 runs it.

Context the builder needs:
- **Order and start gate (R6-ORDER).** Built after slice 06. Slice 09 must be audited and committed
  before this slice's first code commit; design reading may start earlier.
- **Why CREST.** On Tier 5 UMA every openconf TS sample re-converged onto its seed's saddle, and the Cu
  TS ensemble was the seed alone (slice 05). The architect's probe PM13 (CPU, CREST 3.0.2, slice 03's
  frozen atoms) found 17 distinct starts on the Cu TS and none new on the organic TSs, a 0.27 Å
  maximum `$fix` drift and a rotated output frame, a parser crash on single-range `atoms:` lines, and
  38 vs 44 conformers run to run at `-T 8`.
- **Options (R24).** `TSSampler` (`core/selectivity_models.py:100`) → `Literal["openconf","etkdg",
  "crest"]`; `SamplerUsedName` (`:114`) gains `"crest"`. `TSEnsembleOptions` (`:196`) gains
  `crest_method: Literal["gfnff","gfn2"] = "gfnff"` and nothing else: threads, timeout and the CREST
  energy window are **not** plan keys (H-3: ADR-0016 says runtime knobs are never keyed; L-11: no run
  uses a window). Omitted from every dump at its default; add it to `_TS_ADDED_KEYS` (`:120`); the
  byte-equality test stays green with no `plan_sha256` moving. Rewrite `_check_sampler` (`:247`) as a
  `match` on the sampler with one rule for foreign keys, the existing one (`model_fields_set` and not
  None): `openconf_option_with_etkdg` (unchanged), `openconf_option_with_crest`,
  `crest_option_without_crest`. Under `crest`, openconf's `random_seed ≥ 1` and pool checks do not run.
  One test per sampler × foreign key. `ts_crest_settings(options, metal)` in `conformers/ts_sampler.py`
  mirrors `ts_openconf_settings` (`:413`), is pure and returns the effective method. `sampler` never
  enters stage options (T4).
- **The binary (R25, T29).** New `src/eta_rxncat/conformers/crest_sampler.py`, mirroring
  `engines/xtb_subprocess.resolve_binary` (`:51`):
  - resolution `binary=` → `$ETA_RXNCAT_CREST` → `crest` on PATH; `PROVISION_HINT` names the asset
    `crest-gnu-12-ubuntu-latest.tar.xz` of the v3.0.2 release, its sha256
    `8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d`, and the install path
    `~/.local/share/eta-rxncat/crest/3.0.2/`;
  - `parse_crest_version` reads `crest --version` (v3.0.2 prints "Version 3.0.2 … commit (af7eb99)");
    anything else is `crest_version_mismatch`. The binary's sha256 is computed once per process and
    recorded (the probe's binary: `201db7940796c4af3652245ba7c8e1a4234767f4e19223772fbd83098d5f2142`).
    A mid-run change is not detected; say so in the docstring;
  - `CrestUnavailableError(EngineUnavailableError)` (`engines/errors.py:24`) with `.code` ∈
    {`crest_binary_unavailable`, `crest_version_mismatch`, `crest_tmpdir_on_tmpfs`}; the message for
    the first carries `PROVISION_HINT`. Slice 11 calls the check before the lock;
  - **run:** `subprocess.run` with no shell, `start_new_session=True`; on timeout `os.killpg` the
    group; a fresh temp dir under `TMPDIR`, removed in `finally`; a temp root on tmpfs (by
    `/proc/self/mounts`, longest-prefix match) is `crest_tmpdir_on_tmpfs`. Argv `crest seed.xyz
    --gfnff|--gfn2 --cinp constr.inp --subrmsd --chrg <charge> --uhf <multiplicity−1> -T <threads>`.
    Environment `OMP_NUM_THREADS=<threads>`, `OMP_STACKSIZE=500M`, and the child's stack limit raised
    as the probe did (`preexec_fn` with `resource.setrlimit`; tested). **Runtime arguments, recorded,
    never keyed:** threads (default 8, env `ETA_RXNCAT_CREST_THREADS`), timeout (default 1800 s,
    `ETA_RXNCAT_CREST_TIMEOUT_S`) and the memory cap (`ETA_RXNCAT_CREST_MEMORY_MAX_MB`, default unset).
    **Memory cap (T31, R6-H2):** when set, argv is prefixed `systemd-run --user --scope --quiet -p
    MemoryMax=<cap>M -p MemorySwapMax=0`; a unit test asserts the prefix, and the E2E runs once with a
    cap;
  - failures map to the closed codes `exit_<n>`, `timeout`, `no_output`, `parse`, `atom_order_changed`
    (raised as one `CrestRunError(code)`; slice 11 turns it into `seed:crest_failed:<code>`). Messages
    replace the temp dir with `<tmp>` (L-2);
  - **input writer (PM13's parser bug):** `$fix` / `atoms:` the frozen atoms 1-based, `$metadyn` /
    `atoms:` the mobile atoms, compressed to ranges, and **every `atoms:` line has at least two
    comma-separated items**: a single range such as `8-13` crashes v3.0.2 at `parse_xtbinput.f90:719`, so
    it is written `8-12,13`. Unit tests: a single range, a single atom, a contiguous whole-mobile list,
    and a round trip of the probe's frozen list;
  - **parser:** `crest_conformers.xyz` in CREST's order; the element sequence must equal the seed's,
    else `atom_order_changed`; energies (Eh) kept as `energies_hartree` (T30, L-3).
- **Cache (R26, T24, lead CREST-Q4; lore item 11 = ADR-0088).** `StageKind` (`core/models.py:16`) gains
  `"ts_conformer_search"`, **appended** (ADR-0038's additive precedent; `KEY_SCHEMA` unchanged). The
  pinned test `tests/unit/core/test_ts_models.py:181–191` (`kinds[-1] == "ts_opt"`, the exact set) is
  amended to the new last kind and set, never by reordering the Literal; record the amended test's
  old-vs-new mutation check (the old test fails on the new Literal; the new one fails if the kind is
  removed or reordered). `EngineTag` is **unchanged** (ADR-0022): the stage is
  `_with_kind(engine.stage, "ts_conformer_search", options)` keyed with the TS engine's own identity,
  the precedent of the species `conformer_search` stage (`orchestrator/species.py:690`).
  - Key: `build_stage_key(seed_final, stage, engine.identity)`, `frozen_atom_indices` = the frozen
    set ascending, `options` = {`crest.version`, `crest.binary_sha256`, `crest.method`,
    `crest.cinp_sha256`, `crest.impl`: 1} (L-1: `crest.impl` is the invalidation handle for eta's argv
    template and environment, ADR-0016's `engine_impl` pattern).
  - Payload: the **raw** block (coordinates in eta's atom order, CREST's order, `energies_hartree`),
    the `--cinp` text, argv with the binary written `crest` and relative file names, the original wall,
    `n_crest_conformers` and the runtime threads. No stdout tail (L-2).
  - A store-aware `_CrestSearch` in `orchestrator/ts_ensemble.py` (beside `_PreRelax`) does lookup →
    run → save. A hit runs no search; the binary still resolves, because its sha is in the key. A
    failed run writes no row. Slice 11 calls it from the `crest` branch.
  - **Fake binary** (a test script): writes a recorded `crest_conformers.xyz`, honours `--version`, and
    can be told to exit non-zero, sleep past the timeout, fork a sleeping child, or emit a wrong element
    order; it counts its search calls in a file. Tests: a miss runs once and stores; a second call hits
    with 0 searches; a changed frozen set, method, binary sha or `crest.impl` misses; changed threads or
    timeout **hit**; each failure stores nothing; a timeout leaves no process of the group alive.
- **Fixtures (R6-M6; mechanism inputs only).** `tests/data/crest/`, copied from the probe scratch
  (`<home>/.cache/eta-rxncat-tmp/crest-probe/`) and matched by sha256, never from
  `tests/candidate_outputs/`:
  - proline_N GFN-FF `crest_conformers.xyz` (`eb12b91802122da2…`, 92 378 bytes);
  - Cu TS GFN-FF `crest_conformers.xyz` (`cb14c5447e1054d6…`, 837 135 bytes);
  - loose proline_N `crest_conformers.xyz` (`641a85b51a1aa7ea…`, 87 516 bytes);
  - the two seeds they need: proline_N UMA (`639e2605…caac`) and Cu TS GFN2 (`4ec7f3dc…bbc2`).
  The full digests are in the probe scratch; record them in full. `SOURCES.md` names CREST 3.0.2
  (commit `af7eb99`), the argv, the frozen lists, each full sha256, and says "unreviewed slice 05
  output, a mechanism input, not a fixture of record". No dma_O file is committed. If a probe file is
  missing or its sha differs: stop-and-report.
- **pytest marker `crest`** in `pyproject.toml` `addopts` like `xtb` (deselected by default). Under
  `ETA_RXNCAT_ACCEPTANCE=1` the CREST E2E **fails** when `ETA_RXNCAT_CREST` is unset, whatever PATH
  holds (L-8; enforced in `tests/conftest.py` or the E2E's fixture). The proof shows
  `ETA_RXNCAT_ACCEPTANCE=1 uv run --no-sync pytest -m crest <the E2E>` with the variable unset exiting
  ≠ 0 and ≠ 5.
- **Real-binary E2E** (marker `crest`, CPU, about 16 s, through the host line, `--ram-mb 4096`, inside a
  `MemoryMax=4G` scope like the probe): `_CrestSearch` on the proline_N seed with its frozen set into a
  fresh store: exit 0; ≥ 1 conformer; a second call is a hit with no search. Counts only, never exact
  pins (SR-4's CREST clause). Run it once more with `ETA_RXNCAT_CREST_MEMORY_MAX_MB` set.
- **L-10 (reported).** Two GFN-FF runs at `-T 1` on the proline_N seed (CPU, through the line): identical
  conformer blocks or not, with counts. Caching stands either way.
- **Licence (R25).** One `docs/licence-inventory.md` row from PLAN §3's table: CREST
  LGPL-3.0-or-later; tblite, gfnff, gfn0, lwoniom, dftd4 v3.4.0, s-dftd3 v0.7.0 LGPL-3.0; toml-f
  MIT/Apache-2.0; mctc-lib v0.3.1, multicharge v0.2.0 Apache-2.0; OpenBLAS BSD-3-Clause; no MKL.
  Read the two runtime licences the probe could not reach, at their source, and quote the relevant
  text in the proof: GCC 12.3's runtime (libgfortran, libgomp: GPL-3.0 with the GCC Runtime Library
  Exception) and glibc (LGPL-2.1-or-later). They govern distribution of the static binary (crest-lab's
  obligation), not running it. **Stop-and-report only if a text restricts running the binary as a
  separate process.** `tools/licence_gate.py` is unaffected; `tests/unit/test_package.py` asserts
  nothing in `src/` imports or vendors CREST.
- **Host check (M-2).** The in-slot host check (the builder's script, outside the repository) counts a
  long-lived `crest` process as a heavy engine, like xtb. Record the change in the proof.
- **Blast radius (L-6).** Re-run `python3 .agents/scripts/hyper_ledger.py impact --files` with this
  slice's full file list and record it. New planned node `eta_rxncat_crest_sampler`.

## 1. The Confidence Mandate

**Score: 9/10.**
- Every seam exists: `TSSampler`, `_TS_ADDED_KEYS`, `_check_sampler`, `ts_openconf_settings`,
  `resolve_binary`, `build_stage_key`, `_with_kind` and the species `conformer_search` keying were read
  at `8e2aa4c` by the architect and the red team.
- The two v3.0.2 faults (parser crash, drift) are measured with tested fixes (PM13).
- The design needs no CANON amendment (ADR-0016, ADR-0022 hold).
- Residual: the two runtime licence texts (read here; only a run restriction stops the slice).

## Mini-requirements

1. `sampler: crest` and `crest_method` bind, validate per sampler with the three foreign-key codes, and
   are omitted at default; every committed plan and fixture re-dumps byte-equal.
2. `crest_sampler.py` resolves, version-checks and hashes the binary, raises `CrestUnavailableError`
   with its code, and refuses a tmpfs temp root.
3. The writer never emits a one-item `atoms:` line; the parser refuses a changed element order.
4. The runner kills the whole process group on timeout, removes its temp dir, and wraps the child in a
   memory-capped scope when a cap is given; threads, timeout and cap are runtime and recorded.
5. `ts_conformer_search` is appended to `StageKind`; `EngineTag` is unchanged; the amended pinned test
   is mutation-checked both ways.
6. `_CrestSearch` caches the raw block under the R26 key: miss/hit/key-change/runtime-hit/no-failure-row
   tests green on the fake binary.
7. The fixtures and `SOURCES.md` are committed, matched by sha to the probe scratch.
8. The real-binary `crest` E2E is green through the line, and fails under acceptance without
   `ETA_RXNCAT_CREST`; L-10 is reported.
9. The licence row is written with both runtime licences read and quoted.

## 3. Implementation Plan (Task List)

- [x] `python3 .agents/scripts/hyper_codegraph.py index`; confirm slice 09 is audited and committed.
- [x] Options, validation match, `ts_crest_settings`, byte-equality test.
- [x] `crest_sampler.py`: resolution, version, sha, error class, writer, parser, runner.
- [x] `StageKind` append, amended pinned test, `_CrestSearch`, the fake binary and cache tests.
- [x] Fixtures copied by sha; `SOURCES.md`.
- [x] Marker, the acceptance trap, the real-binary E2E and L-10 through the host line.
- [x] Licence row with the runtime licences quoted; `test_package.py` assertion.
- [x] Five oracles; scrub; commit named files; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** add `crest_threads`, `crest_timeout_s` or `crest_ewin_kcal_mol` as plan keys, or key any
  runtime knob.
- **DO NOT** add a CREST `EngineTag`, borrow `xtb_subprocess`, or reorder `StageKind`.
- **DO NOT** write a one-item `atoms:` line, cache a failed run, or put the temp dir on tmpfs.
- **DO NOT** wire CREST into `run_ts_ensemble_detailed` or `search_ts_samples` (slice 11).
- **DO NOT** vendor, link, import or redistribute CREST; never track its `latest` build.
- **DO NOT** copy fixtures from `tests/candidate_outputs/`, read `spec/archive/`, or open Eta_Scripts or
  nMap.
- **DO NOT** run CREST outside the host line.

## Proof contract

- [ ] Options and validation tests, byte-equality green, no `plan_sha256` moved (requirement 1).
- [ ] Binary, error-code, tmpfs, writer and parser tests (requirements 2, 3).
- [ ] Runner tests: process-group kill, temp cleanup, the memory-cap prefix, runtime knobs recorded
      (requirement 4).
- [ ] The `StageKind` diff and the amended test's both-ways mutation check (requirement 5).
- [ ] Cache tests on the fake binary with the search counts (requirement 6).
- [ ] Fixture shas against the probe scratch, `SOURCES.md` (requirement 7).
- [ ] The E2E `job run` lines and exits, the acceptance-trap command and exit, L-10's result
      (requirement 8).
- [ ] The licence row and the quoted runtime licence texts (requirement 9).

## Source material

- Mission §5 R24–R26, T22–T24, T27–T31, PM13, SR-2, SR-4; replan 6 dispositions H-3, L-1, L-2, L-4, L-8,
  L-9, L-10, L-11.
- ADR-0016, ADR-0021, ADR-0022, ADR-0038, ADR-0045 (CANON); ADR-0080, ADR-0081 and PROPOSED ADR-0087,
  ADR-0088.
- `src/eta_rxncat/core/{selectivity_models,models}.py`, `src/eta_rxncat/conformers/ts_sampler.py`,
  `src/eta_rxncat/engines/xtb_subprocess.py`, `src/eta_rxncat/engines/errors.py`,
  `src/eta_rxncat/store/keys.py`, `src/eta_rxncat/orchestrator/{species,ts_ensemble}.py`,
  `tests/unit/core/test_ts_models.py`, `tests/conftest.py`, `pyproject.toml`.
- The probe scratch `<home>/.cache/eta-rxncat-tmp/crest-probe/` (fixtures by sha only).

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.0.3 (frozen atoms, the TS sampler seam), OPR.0.10.0.9 (audited and committed before this
  slice's first code commit), OPR.0.10.0.6 (the lead's order: slice 06 runs first; nothing here depends
  on its content).
