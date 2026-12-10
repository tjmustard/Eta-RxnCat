---
slice: OPR.0.10.4.4
candidate_sha: 0c363ee4276838d5d5ff4f84b036dc0a0307d3fe
artifact_type: guard
verdict: CONCERNING
money_evidence: "builder evidence: byte identity CPA/Ru, NHC 192 fallback, CPA
  17 starts 470 MiB 1141.6 s vs 10351 MiB 1987.4 s unchunked; scrub+1 pytest
  fail from slice 03 proof 02-qa.md home_path, not in diff"
---

# Slice 04 builder evidence (not a QA verdict)

Start 256e25ca952a3d9895d0d951ce67f7845dbc12b6, branch feature/eta-rxncat-v0.10.4. Heavy runs went through
`python3 <openrig-home>/specs/eta-rxncat-hacf/bin/hacf-host.py job run --rig eta-rxncat-hacf --ram-mb N -- <cmd>`
(CPU, in-slot `hostcheck.py cpu`, never `--gpu`). Scratch: `<tmpdir>/v0104-s04/`.

## What changed
- `conformers/_rmsd.py`: `permutations_atoms_basis` (all atoms, else heavy-only on `DedupCappedError`, metals always
  heavy-only); `permutations_and_atoms` is a wrapper; `min_rmsds` chunked under a 256 MiB budget with a running minimum.
  `_proper_rotation_rmsd`, the 0.125 A threshold and `max_automorphisms` are untouched.
- `core/selectivity_models.py`: `TSEnsemble.dedup_atoms` (`heavy_only_fallback` only; omitted from the dump when None).
- `conformers/ts_sampler.py`, `orchestrator/ts_ensemble.py`: both tables use the fallback and record it.
- Tests (new): `tests/unit/conformers/test_min_rmsds_chunked.py`, `test_dedup_fallback.py`,
  `tests/unit/orchestrator/test_dedup_fallback_record.py`. Changed: `test_frozen_atoms.py` (patch target rename).
- CHANGELOG (Added, Changed). The dedup-fallback ADR stays PROPOSED; DISCREPANCIES untouched.

## Byte identity and memory (R13)
The reference test was written first with the v0.10.3 `min_rmsds` body kept verbatim and was green at the base
(5 passed) before any chunking. After chunking, `np.array_equal` holds on: CPA TS-1-major (65,536 x 123) and Ru TS_cis
(32 x 100, 50 heavy), default budget; every chunk shape on Ru (K 1/2/5 x 1..100000 pairs per chunk); on CPA (K 1/2 x
1..100000); the running minimum crossing chunks; `test_the_working_set_stays_within_the_budget` (tracemalloc peak
<= 32 MiB budget where one unchunked copy is > 20x). Two defects were found and fixed on the way: non-C-contiguous chunk
batches gave last-bit (~7e-14) differences through `_proper_rotation_rmsd`'s sum order (fix: reproduce the whole call's
layout, never a 1-pair chunk); a third live copy (fix: `del moved`, peak 1.29x to 0.90x of budget).

## Fallback (R12)
`test_dedup_fallback.py`, 13 tests green via the line: neopentane toy (cap 31,103 falls back to 24 x 17; cap 31,104
unchanged; `heavy_fallback=False` raises; cap 23 still raises); NHC TS5RR/TS5SS raise without the fallback and give
192 x 104 `heavy_only_fallback` with it; CPA under the cap = `all_atoms` 65,536 x 123, equal to the old table; Ru stays
`heavy_only_metal` 32 x 100; the species path still raises `dedup_capped` (proline cap 95); sampler on proline at cap 95
records `heavy_only_fallback`, at 96 None; the dump omits the field at None. Orchestrator record test: 2 passed.

## Re-measure (host line, `--ram-mb 7936`, CPU)
| job | exit | wall | peak RSS | result |
|---|---|---|---|---|
| v0104-s04-cpa (TS-1-major, 95 conformers) | 0 | 1141.6 s (19:01.90) | 481,400 kB (470 MiB) | 17 distinct starts (= resolve), drift_max 0.1206, `dedup_atoms` None |
| v0104-s04-nhc (TS5RR, 165 conformers, gate plan) | 0 | 3.1 s | 347,288 kB | 34 distinct starts, `dedup_atoms: heavy_only_fallback`, 17 excluded `identity_changed`, drift_max 0.7385 |

Resolve's unchunked M-6 run (same block): 1987.4 s (33:07.89), peak 10,351 MiB, same 17 starts and drift. Chunked is
1.74x faster and ~22x lower in memory. **Slice 06 CPA `--ram-mb` = max(7936, 470 + 1024) = 7936.**

NHC drift 0.7385 (extra diagnostic job `v0104-s04-drift`, exit 0): it comes from the 17 excluded `identity_changed`
starts (drift 0.570-0.739; conformer 38 is the maximum). The 34 kept starts span 0.120-0.595; **one kept start is above
0.50 (0.595)**, which slice 05's frozen-drift ceiling would refuse. The 114 merged have max 0.346.

## Mutations (throwaway copy via PYTHONPATH, through the line, copy deleted)
1. Fallback disabled: 5 fallback tests fail (both NHC tests, the sampler test).
2. Per-chunk minimum only: 36 tests fail (running-minimum test, CPA and Ru byte identity).

## Gates (job `v0104-s04-gates`, head 256e25c, job exit 0)
- `uv run --no-sync ruff check .`: exit 0.
- `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`: exit 0 (1456 files).
- `uv run --no-sync mypy`: exit 0 (112 files).
- `python3 tools/publish_scrub.py`: **exit 1**, one violation: `missions/release-0.10.4/slices/03-identity-e2e/proof/02-qa.md`
  `home_path` 1 (baseline 0), a cache-path mention at line 16 of slice 03's audited, committed proof. Not in my diff.
- `uv run --no-sync pytest -q -p no:cacheprovider`: **exit 1**, 1 failed, 5438 passed, 1 skipped, 257 deselected (942.8 s).
  The one failure is `tests/unit/test_publish_scrub.py::test_real_tree_passes_check`, the same slice 03 violation. No pin
  moved (dump-stability and snapshot tests are inside the 5438 passed).

## Disclosures
- Inline heavy probes outside the line (operator flag 03:51Z): `count3.py` (NHC automorphism enumeration at cap 10**7)
  reached 13.9 GB RSS and was killed; `count3.py` rerun at cap 70000 (small); `count4.py` (proline only, 37 atoms, 96 automorphisms, caps <= 100000) and `count.py` (cap 100000) were also inline, as were
  targeted CPA pytest runs (~2 GB). The 12-01 host rule already covered heavy runs; the probes were named explicitly at 03:51Z.
  Everything heavy since went through `job run`.
- First CPA re-measure chain exited 1: my driver `s04_prededup.py` called `_crest_start_check` without `protected`
  (TypeError). A setup error, not a product result. Fixed to the real signature, dry-checked on 2 conformers, resubmitted.
- NHC re-measure uses the NHC gate plan (`uma.gate.plan.yaml`) in my `common.py` copy; the superseded plan excluded both
  dry-check starts as `identity_changed`. `forming_max` comes from the default `TSValidationOptions()`.
- One extra diagnostic job (`v0104-s04-drift`) beyond the two re-measures, for the drift attribution.

## Fix round (lead ruling 12-07 06:45Z)
- Own proof home paths removed (3). Scrub at head b2a711c: exit 0, 0 violations (slice 03's file was fixed by the auditor).
- Declared outside-touch: `orchestrator/refine.py` `_sampler_record` now carries `dedup_atoms` (None is omitted from the dump, so no pin
  moves). New `tests/unit/orchestrator/test_refine_dedup_atoms.py`: 3 passed; under the mutation (field dropped, throwaway copy via
  PYTHONPATH, job `v0104-s04-refine`, exit 0) all 3 fail.
- Gates, job `v0104-s04-gates2`, head b2a711c, job exit 0: ruff check 0, ruff format oracle 0, mypy 0, scrub 0 (0 violations),
  pytest 0 (5442 passed, 1 skipped, 257 deselected, 889.9 s). No pin moved.
- Accepted rulings: species path stays on the old cap (the SPEC scopes the fallback to TS graphs). Chunk budget floor of 2 pairs and the
  leftover-join rule exist because a 1-pair or non-contiguous chunk changes `_proper_rotation_rmsd`'s sum order by ~7e-14; the
  byte-identity tests are the guard, and the join itself is guarded by `test_a_trailing_one_pair_chunk_joins_the_one_before_it` (K=1, best fit at the last automorphism, a budget of m-1 pairs; Ru and CPA[:97]; fails with the two join lines deleted, passes as built, jobs `v0104-s04-seeds` (seed scan; seed 0 differs on both sets) and `v0104-s04-join2`: as built 2 passed, join lines deleted 2 failed and nothing else in the file fails). The NHC kept start at 0.595 A is the passer resolve measured when the 0.50 A ceiling was set;
  slice 05's R14 refuses it.
