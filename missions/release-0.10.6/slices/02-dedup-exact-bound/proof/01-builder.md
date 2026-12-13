---
slice: OPR.0.10.6.2
candidate_sha: 9d32e1268e56493991324796aa49c4153edebd43
artifact_type: guard
verdict: CLEAR
money_evidence: "full suite 5920 passed 1 skipped (extras) and 5917 passed 4
  skipped (no extras), exit 0; replays: 0 wrong skips, merges byte-identical,
  38-58 % of sampler pairs skipped; 9/9 mutations caught"
---

# Builder evidence: OPR.0.10.6.2 an exact RMSD bound in place of the moments pre-filter

Start `92206aec929c111783b5b538e412f7ecbcb8b46b`, build commit `9d32e12`. Builder evidence, not a QA verdict. ADR-0108 is PROPOSED; no lore was written or approved by hand. Scratch: `<scratch>` (scripts, logs, tables); nothing from it is committed. No engine ran. No third-party code or dependency was added or read.

## What changed

- `conformers/pairing.py`: `rmsd_lower_bound` (centre, `numpy.linalg.svd(..., compute_uv=False)`, Mirsky) and `PREFILTER_ROUNDING_ANGSTROM = 1e-9`; `_skips` uses them. Removed `PREFILTER_MOMENT_TOLERANCE_REL`, `prefilter_moment_floor`, `principal_moments`, `moment_difference`, `self._masses`, and the `math`, `inertia_tensor` and `atomic_masses_amu` imports. `record()` writes no tolerance. Docstrings cite ADR-0108.
- `core/selectivity_models.py`: the tolerance is left out whenever it is unset (still read); docstrings.
- `orchestrator/ts_ensemble.py`: one comment.
- `README.md`: one reference entry (Mirsky 1960).
- `docs/prd/v0.10.6/dedup_exact_bound.{md,json}`: the replay report.
- Tests: see "Tests that moved".

## Red at Start, green at End

- Red: the new tests on Start's source, `uv run --no-sync pytest tests/unit/conformers/test_dedup_prefilter.py -q -p no:cacheprovider -k distant`: exit 1, `assert [1] == []` (the old filter paired the straight and folded C6 chain).
- Green: the same command at `9d32e12`: exit 0, 1 passed.

## Property test (`test_the_bound_never_exceeds_the_pairing_rmsd`)

1,024 seeded pairs (200 each of linear, planar, generic, four-atom and two-atom; 24 spherical SF6, because one pairing of it takes about 1.7 s), random rotations and translations, automorphism atom orders, noise 0.05–0.2 Å, half aimed along the principal axes. Bound ≤ pairing RMSD + 1e-9 Å on all; 514 pairs merged; largest bound ÷ limit among the merged: 0.9993. No merged pair is skipped.

## Nearly flat pair (N = 24, seeds 0–59, limit 0.125 Å, `lt`)

The pairing merges all 60 (test). `<scratch>/flat.py`:

| numpy | eigenvalue form skips | first seeds | SVD form skips |
|---|---|---|---|
| 2.4.6 | 34 of 60 | 0, 1, 3, 4, 5, 6, 8, 9 | 0 |
| 2.5.5 | 33 of 60 | 0, 1, 2, 3, 4, 5, 6, 8 | 0 |

## Mutations (`<scratch>/mutate.py`, one at a time on the tree, restored from a byte copy, sha256 checked)

Each run: `uv run --no-sync pytest tests/unit/conformers/test_dedup_prefilter.py tests/unit/orchestrator/test_dedup_prefilter_ts.py -q -p no:cacheprovider`, exit 1 for each.

| Mutation | Red (one named test, total) |
|---|---|
| 1 filter removed | `test_a_distant_pair_is_skipped_without_pairing` (1) |
| 2 eigenvalue form | `test_a_nearly_flat_pair_under_the_limit_merges` (1) |
| 3 division by N dropped | `test_the_bound_never_exceeds_the_pairing_rmsd` (6) |
| 4 centring dropped | `test_the_bound_never_exceeds_the_pairing_rmsd` (4) |
| 5 all atoms | `test_the_bound_leaves_out_the_free_rotor_h` (1) |
| 6 skip returns `same=True` | `test_a_distant_pair_is_skipped_without_pairing` (2) |
| 7 `rmsd_to_seed` through `compare` | `test_a_member_the_filter_would_skip_keeps_its_rmsd_to_seed` (1) |
| 8 constructor filters by default | `test_the_mirror_checks_are_never_filtered` (2) |
| 9 serializer as at Start | `test_the_three_record_shapes` (1) |

## Tests that moved, against the pre-ruled table

| Table row | What was done |
|---|---|
| pinned tolerance and floor | `test_the_tolerance_and_floor_are_pinned` deleted |
| over / under the tolerance; moments ignore rotation and order | rewritten as `test_a_distant_pair_is_skipped_without_pairing`, `test_a_close_pair_is_decided_by_the_pairing`, `test_the_bound_ignores_rotation_translation_and_atom_order` |
| near-linear, band, bowed, diiodobenzene | every structure and merged/not-skipped assertion kept; moment, floor and round-1 assertions dropped; **renamed** `test_the_floor_*` to `test_the_bound_*` |
| record omits both fields at zero | `test_the_three_record_shapes` (no skip; skips; a v0.10.5 record, byte for byte) |
| mirror checks, two bit-identity tests, v0.10.4 round trip | unchanged |
| `test_dedup_prefilter_ts.py` | `_skips` forced true; renamed `test_a_member_the_filter_would_skip_keeps_its_rmsd_to_seed` |
| `test_no_embedding_plan.py` | `undo_prefilter` expects no tolerance; `moved` before `[]`, after `[(5, 25, 202), (4, 26, 210)]` for both parameter sets; no pin or snapshot changed |
| `test_dedup_sites_ts.py` | comments; both count assertions include `pairs_refused` |

Added tests (new, in `test_dedup_prefilter.py`): the turned methyl, the coordinates-never-skipped case, the nearly flat pair, the property test. No other test file changed.

## Replays

Each: `python3 <rig spec>/bin/hacf-host.py job run --job eta-0106-s02-<before|after> --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/slot.sh` (host check first, exit 3 = refuse; then a one-block CPA smoke; then CPA, Ru, NHC), in one detached worktree, removed afterwards. Stores: the private v0.10.4 copies, opened read-only. Script hashes matched the three the SPEC names (`pf.py ee257ba8…`, `ru_replay.py 38a87b26…`, `compare.py fbc22f2c…`). The harness is `pf.py` with the three changes the SPEC lists (the import-path assertion; no `prefilter_moment_floor`; the bound by SVD), plus the full pairing of every skipped pair outside the timing: `s06.py e8ac54c9…`; the gate script `compare.py 7b7db93c…`; `slot.sh 28b986b9…`.

| Run | Code | Job exit, wall with queue | CPA wall, peak RSS | Ru | NHC |
|---|---|---|---|---|---|
| before | `92206ae` | 75 (3600 s), then 0 (3764 s) | 4:06.66, 127,748 kB | 3:22.40, 191,132 kB | 4:54.30, 158,340 kB |
| after | `9d32e12` | 75 (3600 s), then 0 (1622 s) | 4:02.20, 128,424 kB | 3:15.57, 191,836 kB | 4:42.71, 159,596 kB |

The process walls include the harness's untimed full pairing of the skips in the after run; the report's sampler walls leave it out.

Gates, `python3 <scratch>/compare.py <scratch>/before <scratch>/after <scratch>/compare.json`: exit 0, 0 failures.

| Gate | CPA | Ru | NHC |
|---|---|---|---|
| sampler merges byte-identical, starts, searched set | yes | yes | yes |
| ensemble merges and `rmsd_to_seed` identical | 4 of 4 | 4 of 4 | 2 of 2 |
| mapped species dedups identical | none with two inputs | 2 of 2 | 2 of 2 (R2 not mapped) |
| wrong skips | 0 | 0 | 0 |
| count identity | holds | holds | holds |
| sampler pairs skipped | 57.8 % | 52.9 % | 38.3 % |

Coverage gaps: NHC R2 species dedup (both levels) does not map; the raw pool of the pool pre-dedup is not stored. Ru `TS_trans@gfn2_alpb_toluene`: the re-decided `rmsd_to_seed` differs from the stored record in both runs, as in v0.10.5.

Report: `docs/prd/v0.10.6/dedup_exact_bound.md`. Sampler replay, minutes: CPA 4.07 → 1.74, Ru 3.32 → 1.2, NHC 4.86 → 2.92. Share of the v0.10.4 job: CPA 7.1 % → 3.1 %, Ru 2.6 % → 0.9 %, NHC 4.6 % → 2.8 %.

## Crossref check

`curl https://api.crossref.org/works/10.1093/qmath/11.1.50` (no name or address sent): "Symmetric gauge functions and unitarily invariant norms", L. Mirsky, *The Quarterly Journal of Mathematics* 11 (1), 50–59, 1960. It matches the README entry. The paper is cited, not copied; no code of any third party was read.

## Checks at `9d32e12`

| Command | Exit |
|---|---|
| `uv run --no-sync ruff check .` | 0 |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0, 1644 files |
| `uv run --no-sync mypy` | 0, 116 source files |
| `python3 tools/publish_scrub.py` (report staged) | 0, 5177 files, 0 violations |
| `uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0: 5920 passed, 1 skipped, 272 deselected |
| `<no-extras venv>/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0: 5917 passed, 4 skipped, 272 deselected |

Both suites ran in one host-line job (`eta-0106-s02-suite`, `--ram-mb 4096`, `ETA_RXNCAT_XTB` set), exit 0, wall 3879 s with the queue wait; peak RSS 2,779,036 kB and 2,069,480 kB.

## Ledger and lore

- `hyper_ledger.py ensure-node --from-spec`: exit 0, no change to `eta_rxncat_conformers` (files unchanged; the two globs skipped, both already covered or outside the node).
- `hypergraph_updater.py --from-diff 92206ae --apply --slice OPR.0.10.6.2`: exit 0. Dirty: `eta_rxncat_conformers`, `_core`, `_scaffold`, `_selectivity`, `_species_runner`. `unmapped` holds no file of this build (mission files, `spec/`, untracked files only).
- The updater marked **ADR-0108 and ADR-0109 stale** (`impact`). No lore copy-aside is granted, so the write stands.
