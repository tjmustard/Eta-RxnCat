---
slice: OPR.0.10.5.6
candidate_sha: 164102c
artifact_type: guard
verdict: CLEAR
money_evidence: "fix 2: exact floor W/(1-sqrt(1-0.061))^2 ~1042 W (51cac1e); new
  tests (bowed I2C4, noisy p-C6H4I2) fail on 879e37f's floor, pass on mine;
  replay vs a0106/before 0 gate failures, merges identical, 0 pairs skipped on
  all cases; shares CPA 25.9->7.1, Ru 6.4->2.5, NHC 14.7->4.4 pct (C alone);
  suites extras 5903p/1s, no-extras 5900p/4s exit 0"
---

# Builder evidence, fix round 2: OPR.0.10.5.6, the exact small-moment floor

Start `879e37f` (this slice's last commit, audited FAIL iteration 2 of 5). Fix commits `51cac1e` (code, tests, ADR-0106, lore sync, doc line 11, the carried progress writes) and `164102c` (the doc and JSON re-measured). This is builder evidence, not a QA verdict. ADR-0106 is still PROPOSED. Its two edits are listed below, each under a lead ruling. Nothing was approved. Scratch is `<scratch>/f2/`, and nothing in it is committed. No engine ran, and `tests/candidate_outputs/` and `spec/archive/` were not read.

## The unmet item and the fix

The audit found that round 1's floor, M r² / 0.061, keeps only the second-order term Σ m δd². The first-order term 2 Σ m d·δd, about 2 √(I M) r, let merged copies read over 0.061, so the filter skipped them. The audit's probes were bowed I–C≡C–C≡C–I and noisy p-C₆H₄I₂. Lead ruling (12-11 01:5xZ): option A, a floor from the first-order bound.

**The floor is now exact, not an estimate.** `prefilter_moment_floor(masses, r)` = W / (1 − √(1 − 0.061))² ≈ 1,041.935 W.

- **What a merged pair satisfies.** Take a pair the pairing merges (`same_structure`: RMSD ≤ r, or < r, over the N `graph.keep` atoms at unit mass; every displacement < D = 0.781 Å). Its mapping is an automorphism that keeps each element (`is_automorphism` checks symbols), and its rotation is proper. Neither changes a principal moment. After the fit, the residuals e satisfy Σ|e_i|² ≤ N r² and |e_i| < D.
- **The bound on each moment.** For a unit axis v, vᵀ I v is the squared length of the vector (√m_i × the offset of atom i from the centre of mass, perpendicular to v). That vector is linear in the coordinates, so its length changes by at most √(Σ m|e − ē|²) ≤ √W.
  - The min-max theorem carries this to each sorted moment: |√I_k^a − √I_k^b| ≤ √W.
  - The first-order term is included. The bound is exact, not a series.
- **W at its worst case.** W is the largest Σ m|e|² the two limits allow: N r² of unit-mass residual on the heaviest atoms first, each up to D². This covers displacement concentrated on heavy atoms, the case the audit named.
- **The floor.** With I = max(I_k^a, I_k^b), the relative difference is at most 1 − (1 − √(W/I))². That is ≤ 0.061 whenever I ≥ the floor.
  - So a counted component can never pass the tolerance for a merged pair, and one below the floor does not count.
  - So the filter never skips a pair the pairing would merge.
  - **The one gap, stated:** floating-point rounding in the moments (about 1e-12 relative) at a pair exactly on the bound.
- **Values at r = 0.125 Å:** 12,396.2 amu·Å² for I–C≡C–C≡C–I (6 × 0.125² = 0.09375 Å² on one iodine) and 1,563 for butane's 8 kept atoms. On the replayed cases, the upper bounds from all atoms of the heaviest structure (`f2/case_floors.py`, exit 0) are CPA ≤ 121,530, Ru ≤ 96,496 and NHC ≤ 37,236 amu·Å².

**The words, as edited.**
- **The `prefilter_moment_floor` docstring** gives the bound step by step and its one gap. The round-1 claim "first-order in the near-axis atoms; a component far from zero is covered by the measured tolerance" is gone.
- **ADR-0106 decision 1, the floor line** (lead ruling for this round): the rule, W and the √I bound, with "never skips a pair the pairing would merge" and the rounding gap.
- **ADR-0106 decision 1, the next line** (lead ruling 12-11 01:56Z, on my question row): "It is a measured bound, not a proof … The safety rests on decision 2's measurement and its stop rule" is replaced. The new line: "Without the floor this would be a measured bound only: a 0.125 Å RMSD does not cap the relative difference of a small moment. With the floor it is exact (above), floating-point rounding at the exact bound aside, and decision 2's measurement and stop rule remain the check on the stored blocks."
- **Lore sync.** `hyper_lore.py sync`, exit 0 ("ADR-0106 sha"). `hyper_lore.py list --json` reads ADR-0106 PROPOSED.
- **`docs/prd/v0.10.5/dedup_prefilter.md` line 11** (the rule), in `51cac1e`. The measured lines (the old line 84, the tables, the shares, the jobs) and the JSON were regenerated from the records in `164102c` by `f2/make_doc2.py`. That generator is round 0's `s0106/make_doc.py` with the floor text, the after sha and two data-driven sentences changed. A dry run on round 1's records reproduced the committed doc except for those intended lines.

## Tests

| Test | What it pins |
|---|---|
| `test_the_tolerance_and_floor_are_pinned` | 0.061; the factor 1,041.935; I₂C₄ = m_I × 6 r² × factor = 12,396.2; a 100-atom mixed case filling D², D², then the remainder (73,478.8); independent of atom order |
| `test_the_floor_keeps_every_bowed_copy_the_pairing_merges` (**new**, audit probe 2) | I₂C₄ bow, ends-only (the residual on the iodines) and bigbow, 15 pairs. All 15 are merged by the unfiltered pairing and none is pre-filtered. Round 1's floor would skip 4 (asserted) |
| `test_the_floor_keeps_every_noisy_diiodobenzene_copy_the_pairing_merges` (**new**, audit probe 3) | p-C₆H₄I₂, seeded rng 20261211, 100 copies each at σ = 0.05 and 0.07 Å. Every merged copy (> 150) is kept for the pairing. On each one's own pairing residuals: Σ m|e|² ≤ W, and \|√I_k^a − √I_k^b\| ≤ √(Σ m\|e\|²) for all k. Round 1's floor would skip some (asserted > 0) |
| `test_the_floor_covers_the_band_up_to_noise_over_the_tolerance` (round 1, kept) | the bowed 0.30 / 0.40 pair; docstring updated to the new floor value |
| `test_the_floor_keeps_a_near_linear_copy_for_the_pairing` | unchanged except for the floor call |
| `test_a_pair_over_the_tolerance_is_not_paired`, `test_a_pair_under_the_tolerance_is_decided_by_the_pairing` | **moved from butane to a planar C12 zigzag chain**, straight vs folded / straight vs a rotated noisy copy. Under the exact floor, butane's moments (≤ 110) are all below its floor (1,563), so it is never skipped. The chain's two large moments (2,798 / 2,824) are above its floor (2,344). The assertions are unchanged |

Mutations (`f2/mutate.py` → `f2/mutate.log`, exit 0). Each runs on a scratch copy of src with `PYTHONPATH` first, and the import path printed is the copy's. Tests: `test_dedup_prefilter.py` + `test_dedup_prefilter_ts.py`.

| Mutant | Exit | Failing tests |
|---|---|---|
| unmutated (51cac1e) | 0 | 14 passed |
| **round 1's floor M r² / 0.061 (879e37f)** | 1 | pin, **bowed-copies**, **diiodobenzene** |
| the audit's estimate 1,075 M r² (even spread, no heavy-atom case) | 1 | pin, **diiodobenzene** |
| floor = M r² (the noise) | 1 | pin, band, bowed-copies, diiodobenzene |
| floor 10.0 (6902431) | 1 | pin, band, bowed-copies, diiodobenzene |
| floor 0.0 (dropped) | 1 | pin, near-linear, band, bowed-copies, diiodobenzene |
| filter removed (`_skips` → False) | 1 | over-tolerance, TS seed |
| tolerance → 0.0 at the skip | 1 | under-tolerance |
| a skip returned `same=True` | 1 | over-tolerance, TS seed |
| seed RMSD through `compare` (`ts_ensemble.py`) | 1 | TS seed |

The "fails on 879e37f, passes on mine" requirement is met through the first row. That mutant is 879e37f's floor formula, placed in this commit's code. The new tests call `prefilter_moment_floor(masses, r)`, which 879e37f does not have (it takes a total mass), so running them on 879e37f's src unchanged would fail on the signature, not on the floor. Both new tests also assert the round-1 skip count directly (4 bowed; > 0 noisy).

## The replay: merges byte-identical; the filter skips nothing on these cases

Driver `f2/drive.sh replay 51cac1e…`. It runs one host-line job (`--ram-mb 4096`). The slot first runs the host check `r0105/scripts/hostcheck.py 4096` as a blocking call (exit 3 = refuse, resubmitted). CUDA is hidden for the replay only.

- **The after replay.** Job `exec0105-06-fix2-after`, try 1, exit 0, job wall 1,350 s. `r0105/wt` was at `51cac1eca591…`, and the sha was checked in the slot. The harness was sha-checked: `a0106/s06.py` 775d03b4…, `s06/ru_replay.py` 38a87b26….
  - CPA 4:03.00 / 125,292 KB; Ru 3:14.67 / 187,796 KB; NHC 4:42.24 / 153,284 KB.
- **The comparison.** `compare.py a0106/before f2/after f2/compare.json` (compare.py fbc22f2c…, the audit's before at 7d8d02f): exit 0, **0 gate failures**.
  - The merge lists are byte-identical on all 6 sampler blocks.
  - The 10 TS ensembles and the 4 mapped species dedups are identical, and `rmsd_to_seed` is identical. The 2 NHC R2 species dedups remain the stated coverage gap.
  - The count identity holds per block. The largest merged-pair moment difference is 0.030616.
- **Pre-filtered: 0 on every block and every ensemble.** CPA 0 of 17,767, Ru 0 of 21,515, NHC 0 of 32,539. No component at or above its pair's floor differed by more than 0.061. Under the exact floor, A removes no pairing on these three cases; round 1 skipped 32.9 / 58.9 / 20.0 %.
- **Shares, before → after, against 10 % (measured, never tuned):** CPA 25.9 → 7.1 %, Ru 6.4 → 2.5 %, NHC 14.7 → 4.4 %. All are below 10 %, from C's per-pair speedup alone (pairing ms per pair: 49.4 → 13.21, 22.89 → 8.5, 28.51 → 8.39). The profile and speedup evidence is unchanged from `01-builder.md` §2.

## The pre-ruled pin move no longer occurs

`test_no_embedding_plan` pairs each skipped pair aside (slice 06's pre-ruled pin move). Under the exact floor the toy runs skip no pair, so `undo_prefilter` returns `[]`, and the records equal the sha-pinned snapshots unmoved. The assertion `assert moved` is now `assert moved == []`, with a comment. No snapshot or pin sha was edited.

`test_dedup_prefilter_ts` needs a toy member beyond the tolerance from the seed, and the exact floor leaves none. That test now sets `prefilter_moment_floor` to 0 with monkeypatch. It tests the seed-RMSD site's route, not the floor. Its mutation (the seed RMSD through `compare`) is still caught.

## Ledger and progress

- **`ensure-node`.** `hyper_ledger.py ensure-node --from-spec <slice>/SPEC.md`, exit 0, "no change". It skipped the two glob touches and the two files owned by other nodes, as before. The node's `files` are unchanged (7 entries before and after, `f2/node-before.txt` = `node-after.txt`).
- **The updater.** `hypergraph_updater.py --from-diff 879e37f --apply --slice OPR.0.10.5.6 --json`, exit 0, run once after `hyper_codegraph.py index` (index: ok).
  - Nodes: conformers, scaffold, species_runner (already dirty: "no change"). Radius 11. `code_graph` ok.
  - Unmapped: 124. None are src, `tests/unit` or `docs/prd` paths: spec 115, `.claude` 3, missions 3 (the progress files), the ADR-0106 file, the untracked `tests/test_hacf_readme.py`, `uma_LICENSE.txt`.
  - There were no lore stale candidates, and `lore_hypergraph.yml` and `lore/MAP.md` are sha-identical across the run. `spec/compiled/architecture.yml` is unchanged (tracked; no diff).
- **Progress.** `executing` (detail: fix round 2, Start 879e37f, `escape_tracking: v1`), then `executed` with a detail line. Both exit 0. The auditor's `audit_failed` writes are carried in `51cac1e`.

## Gates

| Check | Command | Exit / result |
|---|---|---|
| ruff | `.venv/bin/ruff check .` | 0 |
| format oracle | `.venv/bin/ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0, 1619 files |
| mypy | `.venv/bin/mypy --cache-dir <scratch>` | 0, 116 files |
| slice lint | `hyper_spec.py lint missions/release-0.10.5/slices/06-dedup-prefilter` | 0, ok |
| targeted | `pytest tests/unit/conformers tests/unit/orchestrator/test_dedup_prefilter_ts.py tests/unit/orchestrator/test_no_embedding_plan.py tests/unit/orchestrator/test_dedup_sites_ts.py` | 0, 448 passed, 2 skipped |
| extras suite | job `exec0105-06-fix2-suite`, main checkout at `164102c`, `uv run --no-sync pytest -q -p no:cacheprovider -rs`, CUDA visible | 0: 5903 passed, 1 skipped, 1286 s, peak RSS 2.64 GiB |
| no-extras suite | same job, `x0105-04/noextras` python (numpy 2.5.5, editable install of this checkout) | 0: 5900 passed, 4 skipped, 1162 s, peak RSS 1.97 GiB |
| scrub | `python3 tools/publish_scrub.py`, after this proof | recorded in the handoff |
