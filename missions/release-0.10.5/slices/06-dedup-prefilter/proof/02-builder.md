---
slice: OPR.0.10.5.6
candidate_sha: 142d634
artifact_type: guard
verdict: CLEAR
money_evidence: "fix 1: floor M r^2/0.061 per pair (max 275.4 on the cases, <
  1311); band test fails on 6902431's 10, passes on 142d634; after replay vs
  a0106/before 0 gate failures, skips identical to 6902431's after; shares CPA
  25.9->4.8, Ru 6.4->0.9, NHC 14.7->3.5 pct; suites extras 5901p/1s, no-extras
  5898p/4s exit 0"
---

# Builder evidence, fix round 1: OPR.0.10.5.6, the small-moment floor

Start `6902431` (this slice's last commit, audited FAIL iteration 1 of 5). Fix commit `142d634`. `cba62c8` (TJ's ADR-0102..0105 approval) and `dd0c349` (HACF v0.6.14 kit) sit between them and are not this slice's. This is builder evidence, not a QA verdict. ADR-0106 is still PROPOSED. The only lore edit is its decision 1 floor line, under the lead's ruling for this round, synced with `hyper_lore.py sync`. Nothing was approved. Scratch is `<scratch>/s06-fix1/`, and nothing in it is committed. No engine ran, and `tests/candidate_outputs/` and `spec/archive/` were not read.

## The unmet item and the fix

The audit found that the 10 amu·Å² floor was the noise δ ≈ M × r² itself, at an M of 640 that nothing explained. A component of size I reads as a relative difference of up to δ / I, so it passes 0.061 for every I < δ / 0.061.

- **The floor is now `prefilter_moment_floor(M, r) = M × r² / 0.061`, per pair.** M is the mass of the pairing's own atoms (`graph.keep`). r is the RMSD the site compares with. It replaces `PREFILTER_MOMENT_FLOOR_AMU_ANGSTROM2`. The constant's docstring states the reasoning. M is per pair, not a stated constant, because one M under-protects every heavier structure. Examples at r = 0.125 Å: 12.8 amu·Å² for H–C≡C–C≡C–H, 13.3 for butane (its own atoms), 77.3 for I–C≡C–C≡C–I.
- **The model is stated honestly.** δ ≈ M r² is first-order in near-axis atoms only. A component far from zero is covered by the measured tolerance, which ADR-0106 calls "a measured bound, not a proof".
- **The floor can only make the filter skip less** (the counted set shrinks).
- **Ceiling.** The heaviest structure in the three replayed cases is 1,075.2 amu (CPA), so the floor there is at most 275.4 amu·Å². The smallest moment the stored blocks compare is 1,311. The floor reaches 1,311 only above M = 5,118 amu. Script: `<scratch>/s06-fix1/case_masses.py`, exit 0.
- **Changed with it:**
  - `moment_difference(a, b, floor)` takes the floor.
  - `_skips(ref, other, rmsd_max)` takes the site's RMSD.
  - The three tests that call `_skips` or `moment_difference` follow the new signatures (all under `tests/unit/**`).
  - ADR-0106 decision 1's floor line.
  - `docs/prd/v0.10.5/dedup_prefilter.md`, line 11 (the rule) and line 84 (the measured bound). The lead named line 11; line 84 carried the same 10 amu·Å².
  - `dedup_prefilter.json`: `floor_amu_angstrom2: 10.0` is replaced by `floor_amu_angstrom2_max: 275.4` and `floor_rule`. No test reads the file (`git grep dedup_prefilter.json -- src tests`: no hit).

## The band test, failing on the old floor and passing on the new one

`test_the_floor_covers_the_band_up_to_noise_over_the_tolerance` is the audit's probe: two bowed I–C≡C–C≡C–I copies at 0.30 / 0.40 Å. Their smallest moments are 7.293 and 12.966, with a relative difference of 0.4375. The test asserts:

- that 10 ≤ 12.966 < the floor of 77.3;
- that the unfiltered pairing merges the copies;
- that the filtered `build` pairs them (not prefiltered) and merges them.

Mutations (`<scratch>/s06-fix1/mutate.sh`, log `mutate.log`). Each runs on a scratch copy of src with `PYTHONPATH` first and the import path printed, over `test_dedup_prefilter.py` + `test_dedup_prefilter_ts.py`:

| Floor | Exit | Failing tests |
|---|---|---|
| unmutated (142d634) | 0 | 12 passed |
| `return 10.0` (6902431's floor) | 1 | `test_the_tolerance_and_floor_are_pinned`, **`test_the_floor_covers_the_band_up_to_noise_over_the_tolerance`** |
| `M × r²` (the noise, not over the tolerance) | 1 | the pin test, the band test |
| `0.0` (floor dropped) | 1 | the pin test, `test_the_floor_keeps_a_near_linear_copy_for_the_pairing`, the band test |

The audit's probe was rerun at 142d634 (`<scratch>/s06-fix1/floor_probe_fix1.py`, exit 0). All five pairs, including 0.30 / 0.40, now read `on: same=True prefiltered=False`, matching the unfiltered pairing. At 6902431 the 0.30 / 0.40 pair was skipped.

## The replay: no merge and no skip changed

Driver `<scratch>/s06-fix1/drive.sh` ran one host-line job per step (`--ram-mb 4096`). Each slot first runs the host check `r0105/scripts/hostcheck.py 4096` as a blocking call (exit 3 = refuse). CUDA is hidden for the replay only.

- **The after replay.** Job `exec0105-06-fix1-after` ran with `r0105/wt` checked out at `142d634f…` and the sha checked inside the slot. It used the sha-checked harness (`a0106/s06.py` 775d03b4…, `s06/ru_replay.py` 38a87b26…). Exit 0, job wall 548 s, which includes waiting on another rig's lock. Walls and peak RSS: CPA 2:46.91 / 125,300 KB, Ru 1:08.65 / 188,256 KB, NHC 3:42.28 / 152,872 KB.
- **The comparison.** `compare.py a0106/before s06-fix1/after compare.json` (`compare.py` fbc22f2c…, the audit's before): exit 0, **0 gate failures**:
  - merge lists are byte-identical on all 6 sampler blocks;
  - the 10 TS ensembles and the 4 mapped species dedups are identical, and `rmsd_to_seed` is identical;
  - the count identity holds per block;
  - the largest merged-pair moment difference is 0.030616.
- **The same as the audit's 6902431 after.** `vs_audit_after.py`, exit 0, compared every non-timing field of this compare.json with the audit's. The only differences are 3 peak-RSS values, so the skip counts are identical: CPA 5,838, NHC 6,506, Ru 12,668. The floor changed no decision on the stored blocks.
- **Shares, before → after, against 10 %:** CPA 25.9 → 4.8 %, Ru 6.4 → 0.9 %, NHC 14.7 → 3.5 %. All are below 10 %.

## Ledger and progress

- **`ensure-node`.** `hyper_ledger.py ensure-node --from-spec <slice>/SPEC.md` exit 0, "no change". It skipped the two glob touches, as before, and the two files owned by other nodes. The node's `files` are unchanged (7 entries before and after).
- **The updater.** `hypergraph_updater.py --from-diff 6902431 --apply --slice OPR.0.10.5.6 --json`, exit 0, run once.
  - Nodes: conformers, scaffold, species_runner. Radius 11.
  - Unmapped: 139. None are src, `tests/unit` or `docs/prd` paths: spec 115, `.agents` 9 (the kit commit), lore 7, missions 3, `.claude` 3, tests 1 (the untracked `test_hacf_readme.py`), `uma_LICENSE.txt`.
  - The code graph read `stale_index`. There were no lore stale candidates, and `lore_hypergraph.yml` and `lore/MAP.md` are sha-identical across the run.
- **Progress:** `executing` (detail: fix round 1, Start 6902431, `escape_tracking: v1`), then `executed` with a detail line. Both exit 0. The auditor's `audit_failed` writes are carried in 142d634.

## Gates

| Check | Command | Exit / result |
|---|---|---|
| ruff | `.venv/bin/ruff check .` | 0 |
| format oracle | `.venv/bin/ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0, 1618 files |
| mypy | `.venv/bin/mypy --cache-dir <scratch>` | 0, 116 files |
| targeted | `pytest tests/unit/conformers tests/unit/orchestrator/test_dedup_prefilter_ts.py tests/unit/orchestrator/test_no_embedding_plan.py` | 0, 436 passed, 2 skipped |
| extras suite | job `exec0105-06-fix1-suite`, main checkout at 142d634, `uv run --no-sync pytest -q -p no:cacheprovider -rs`, CUDA visible | 0: 5901 passed, 1 skipped, 1039 s, peak RSS 2.63 GiB |
| no-extras suite | same job, `x0105-04/noextras` python (numpy 2.5.5, editable install of this checkout) | 0: 5898 passed, 4 skipped, 820 s, peak RSS 1.98 GiB |
| scrub | `python3 tools/publish_scrub.py`, after this proof | recorded in the handoff |
