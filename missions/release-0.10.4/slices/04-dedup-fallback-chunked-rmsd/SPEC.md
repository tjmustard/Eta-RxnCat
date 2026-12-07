---
id: OPR.0.10.4.4
slice: 04-dedup-fallback-chunked-rmsd
mission: release-0.10.4
status: active
stage: wip
verified: "2026-12-06 against scaffold (hyper_scope slice create)"
created: "2026-12-06"
intent: "Let an over-cap non-metal TS graph dedup on heavy atoms only (recorded as heavy_only_fallback; TJ Q-I2 A), chunk min_rmsds so its memory is bounded with byte-identical results (lead F-5), and re-measure the CPA pre-dedup through the host line to set slice 06's CPA reservation."
depends_on: [OPR.0.10.4.3]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: audit_failed
node_id: eta_rxncat_conformers
parent: null
hacf_touches: [src/eta_rxncat/conformers/_rmsd.py, src/eta_rxncat/conformers/ts_sampler.py, src/eta_rxncat/orchestrator/ts_ensemble.py, src/eta_rxncat/core/selectivity_models.py, "tests/unit/**", "docs/prd/v0.10.4/**", CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Heavy-only dedup fallback for over-cap non-metal graphs, and a chunked min_rmsds

## Intent

This slice does two things:
- It lets a non-metal TS graph whose H-included automorphism count exceeds the cap dedup on heavy atoms only, as metals already do (TJ Q-I2 A), so NHC's TSs can be sampled. The basis change is recorded.
- It processes `min_rmsds` in bounded chunks, so the CPA pre-dedup no longer needs 10 GiB. Its results stay byte-identical (lead F-5 ruling, 12-06).

The slice re-measures the CPA pre-dedup to set slice 06's CPA reservation. Mission R12–R13; RT-15 and RT-16. CPU only. One measurement job goes through the line.

**Context the builder needs** (re-derived by resolve at `b438fcd`; re-derive any `~` line that moved):

- **Fallback (R12).**
  - Today `permutations_and_atoms` (`conformers/_rmsd.py` ~36) builds the H-included table for a non-metal graph and raises `DedupCappedError` above `max_automorphisms` (100,000). The heavy-only path is used only for metals.
  - **New:** a non-metal graph whose H-included count exceeds the cap uses the heavy-only path instead, and the caller records `dedup_atoms: heavy_only_fallback` on the ensemble. Leave it out of the dump at the default, and use `heavy_only_metal` for the existing metal path if a value is recorded at all.
  - It applies in the sampler's own table too (`conformers/ts_sampler.py` ~683), which fixes ADR-0092's latent uncaught raise.
  - **Any graph under the cap is unchanged.** No shipped result can move: every shipped plan is seeds-only and builds no table (ADR-0092).
  - The minima's SMILES path (`_graph`) is not touched: CPA A-1/B-1 32,768 and NHC M4 41,472 / R2 48 are all under the cap.
  - Counts to reproduce through the real path:

    | Graph | H-included | Heavy-only |
    |---|---|---|
    | NHC TS5RR/TS5SS SI | 1,990,656 | **192** (also 192 on the seed graph; ~0.7 ms per comparison, resolve M-5) |
    | Ru TS_cis | — | 32 on SI, **8** on the seed-end graph (RT-16) |

  - **Lore:** the dedup-fallback ADR (registered PROPOSED at compile) amends CANON ADR-0044. It states the basis change: 0.125 Å was calibrated with H; a heavy-only RMSD is smaller, so the fallback merges more, and each merge loses at most RT ln 2 = 0.41 kcal/mol of Boltzmann weight. It keeps the > 0.05 kcal/mol merge flag. The lead opens its approval row at this slice's PASS.
- **Chunked `min_rmsds` (R13).**
  - Today (`conformers/_rmsd.py` ~134-155) `stacked[:, perms][:, :, atoms]` materialises K × M × n × 3 floats, plus the centred copy and the rotation workspace. With CPA's M = 65,536 and n = 123, one call against 10 kept starts peaked at ~5.9 GB (M-5), and the whole pre-dedup over 95 CREST conformers at **10,351 MiB in 1,987 s** (M-6).
  - **New:** iterate over the permutation axis (and, if needed, over K) in chunks, so peak memory per call is bounded by a stated budget. Keep the running minimum per K.
  - **Results must be byte-identical** to today's: `np.array_equal` on the returned float64 arrays, not approx. Test that on a fixed CPA set and a fixed Ru set, built from committed fixture geometries read by path, against the unchunked reference implementation kept in the test.
  - A memory-bound test, e.g. `tracemalloc` peak over a call with M large, asserts the stated budget.
  - Do not change `_proper_rotation_rmsd`'s arithmetic. Chunk boundaries must not change float summation order inside one RMSD.
- **Re-measure (R13).** Through the host line (SR-2), CPU, `--ram-mb 7936`:
  - Run eta's real `search_ts_samples(..., TSEnsembleOptions(sampler="crest"), crest_block=..., crest_check=_crest_start_check(...))` over resolve's M-6 CPA block:
    - `<home>/.cache/eta-rxncat-tmp/v0104-resolve/m6_block_TS-1-major.json`, sha256 `46aabc98c6327852b6913926d11592795a842daf11af3140a6c3e5bb538526a5`, 95 conformers;
    - resolve's driver for the same call is `m6_prededup.py`, sha256 `8c2d3598…`.
  - Record wall and peak RSS (`/usr/bin/time -v`), and the distinct starts (resolve's unchunked result: **17**; the chunked one must equal it).
  - **Slice 06's CPA reservation = max(7936, this peak + 1 GiB).** Write it in the proof.
  - Rerun on the NHC block for the fallback (`m6_block_TS5RR.json`, sha256 `c95651da…`), recording the distinct starts.
- **Readers.** `conformers/_rmsd.py`, `conformers/ts_sampler.py`, `orchestrator/ts_ensemble.py` (record), `core/selectivity_models.py` (the `dedup_atoms` field on the ensemble record). Tests: `tests/unit/conformers/**`.
- **Ledger.** Node `eta_rxncat_conformers`. `architecture.yml` is not in touches.
- **Seat rules.** Mission §5 SR-1…SR-8 are normative.

## 1. The Confidence Mandate

**Score: 9/10.**
- The fallback copies the shipped metal path.
- Chunking an argmin over an axis is exact when each RMSD's own arithmetic is unchanged.

Residual: a NumPy reduction order that differs by chunk shape. The byte-identity test on real geometries catches it.

## Mini-requirements

1. **Over-cap fallback.** A non-metal graph over the cap dedups heavy-only, and `dedup_atoms: heavy_only_fallback` is recorded. Under the cap, nothing changes (tested with a toy over-cap graph and NHC's real TS graph → 192).
2. The sampler table uses the same fallback; ADR-0092's uncaught raise is gone (tested).
3. **Chunked `min_rmsds`.** It returns arrays byte-identical to the unchunked reference on the fixed CPA and Ru sets, and its memory stays within the stated budget (tested).
4. **The CPA re-measure through the line:** wall, peak RSS, 17 distinct starts, and the slice 06 CPA reservation computed. NHC: distinct starts recorded.
5. CHANGELOG: the fallback (ADR PROPOSED) and the memory change (no result change).

## 3. Implementation Plan (Task List)

- [x] Index. Set progress to `executing`. Run the pins at the base.
- [x] Write the reference-implementation test **first** (unchunked copy, fixed sets), green at the base. Then chunk.
- [x] The fallback in both tables; the record field; tests.
- [x] The re-measure jobs through the line; CHANGELOG; scrub; suites; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change the 0.125 Å threshold, `max_automorphisms`, `_proper_rotation_rmsd`'s arithmetic or any dedup result for an under-cap graph.
- **DO NOT** touch the minima's SMILES `_graph` path.
- **DO NOT** run UMA or an E2E here. The re-measure is the sampler call only.
- **DO NOT** read `spec/archive/` or `tests/candidate_outputs/`; never open Eta_Scripts/nMap.

## Proof contract

- [x] The byte-identity tests (CPA and Ru) and the memory-bound test: their names and results.
- [x] Fallback tests: toy graph, NHC TS 192, the sampler table, the under-cap no-change case.
- [x] Re-measure jobs: `job run` lines, exits, walls, peak RSS, distinct starts (CPA 17; NHC as found), and **the slice 06 CPA `--ram-mb`**.
- [x] Mutations (auditor, worktree): fallback disabled → the NHC test raises; chunk minimum taken per chunk only (not running) → the byte-identity test fails.
- [x] ruff check, the ruff format oracle, mypy, full pytest and the scrub, each with its command and exit.

## Source material

- The mission SPEC (§5 R12–R13, F-5, the resolve measurements M-5/M-6); ADR-0044, ADR-0092.
- `conformers/_rmsd.py`, `conformers/ts_sampler.py`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- OPR.0.10.4.3 (one slice at a time on the ledger; the identity E2E closes part 1 first).
