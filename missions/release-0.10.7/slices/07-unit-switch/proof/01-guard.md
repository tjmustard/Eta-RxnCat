---
slice: OPR.0.10.7.7
candidate_sha: 3ef0098
artifact_type: guard
verdict: PASS
money_evidence: "82 modules switched; hidden-23 fails only e2e + ruled five_tier exception; suites 6388/6251 passed, exit 0; mix2 514 passed input-only; 3 never-run modules exit 0"
---

# Slice 07 (OPR.0.10.7.7): the unit and integration tests read our structures

Start `f9862dc`. Code commit `3ef0098` (42 files; no `src/` change; nothing pushed). HACF v0.6.18.
Every suite and measure ran as a host-line job (`hacf-host.py job run`, 4096 MiB, `--wait-s 3600`, CPU only). The rig's runs-alone flag (to 2026-12-28) queued each job behind ts-hacf's. Scratch is under `<scratch>/s07/`; no coordinate is in this file.

## 1. The modules: before and after

- **Hidden-23 at Start** (throwaway worktree, 23 files removed, `--continue-on-collection-errors`): 105 modules fail, 23 in `tests/e2e/` and **82 outside**. Resolve's list was 81 outside. **One joiner: `tests/unit/test_own_plans.py`**, ruled in scope (lead, 12-23 22:29Z); its mutation proof is in section 6.
- **After** (commit tree, same hiding, unit and integration, job `r6`): 5508 passed, 1 skipped, 88 deselected, 1 error. The error is a collection failure of `tests/unit/test_five_tier_harness.py` and nothing else: every other module outside `tests/e2e/` passes with the 23 hidden. (Earlier run `r4`: the same module's 41 regeneration tests failed, all `FileNotFoundError` on old files, nothing else.)
- **The listed exception.** `test_five_tier_harness` regenerates the committed plans, which still name the old files. Lead ruling 12-24 00:30Z, option 2: a listed done-check exception that goes to slice 08. Unhidden (old files present) it passes (job `fullsi3`, `mix2`).
- **How the 82 switch.** `tests/our_structures.py` (new): `our_xyz(role-or-old-name)` returns `tests/fixtures/v0.10.7/structures/<role>.result.xyz` for a TS role and `.relaxed.xyz` for a molecule or product; the three eta-embedded `r_*` files stay in `e2e5/xyz`; `O_13` raises (dropped by TJ). `resolve_path` redirects a path in an old folder to `our_xyz`. Shared-helper edits (listed because the SPEC says to list them): `tests/e2e/fixtures.py` (`read_xyz`), `tests/e2e/m1.py` (`load_m1` input shas via `resolve_path`), `tests/integration/conftest.py` (`_read_xyz`), `tests/e2e/test_v070_stalls.py` (`len(paths)` 3 to 2, forced by the removed run record). `tests/e2e/plans.py` is unchanged (ruling 5).
- **The conftest redirect (ruling A, 12-23 22:37Z).** `tests/conftest.py` patches `run_plan._case_file` to read `resolve_path(path)` and a module-scoped autouse fixture turns the redirect on for every module except those under `tests/e2e/` and `test_five_tier_harness`. The committed plans still name the old files, and a plan digest embeds the seed geometry, so the digest pins move. **This overrides "plan pins hold"**; slices 08 and 09 replace the plans and remove the redirect. No plan file, limit or window changes.
- **Suites unhidden vs slice 06** (6389 / 6252 / 6249 passed, exit 0): `fullsi3` (extras, SI) **6388 passed**, 1 skipped, exit 0; `fullnosi3` (no SI) **6251 passed**, 138 skipped, exit 0. Each is one below slice 06. I did not itemise the one test; the slice removes a run record from a parametrised list (`RECORDS_V070` 3 to 2), which is the likely cause. The main checkout holds one extra untracked module (`test_hacf_readme.py`).

## 2. R30: moved values (old / new / reason: our structure replaces the paper structure; limits, windows and tolerances unchanged)

- `test_ts_openconf` free-rotor merge: generated before truncation 2 to 3, sources `openconf:1, openconf:2`, merges `[("seed","openconf:0")]`.
- `test_enumerator`: endo rmsd 0.0354 to 0.0331; mirror 0.4940 to 0.4953; min distance 1.078 to 1.0742.
- `test_ts_windows` forming distances (abs 5e-4, windows unchanged): O_Anti_10 2.163 to 1.984; O_Syn_11 2.159 to 1.9995; N_14 1.750 to 1.8082; N_14_prime 1.775 to 1.8330; N_Anti_12 1.831 to 1.8588; O_13 (1.681) dropped (no file of ours).
- `test_overlap_threshold` (abs 1e-2, threshold 0.350 unchanged): reaction overlap 0.427 to 0.4375; `max_non_reaction_overlap` 0.389 to 0.531.
  - **The largest-overlap question (lead 12-23 23:27Z).** The validator picks the reaction mode as `frequencies[0]`, the lowest frequency (`thermo/ts.py`); `max_non_reaction_overlap` is a diagnostic over the other positive modes and never picks. A largest-overlap pick would have passed `TSx` at 0.50 (the other real mode is 0.531), but the code does not pick that way, so the move is a plain R30 move.
- `test_seeds_only_window`: forming distances now `sorted(...) == approx([1.7381, 1.75], abs=1e-3)` (old: both 1.75).
- `test_no_embedding_plan`: `moved` from `[(5,25,202),(4,26,210)]` to `[(13,17,138),(13,17,138)]`.
- **Plan digests** (17 `test_dump_stability`, 6 `test_plan_digest_pins`, 11 E2E9 rows in `test_seeds_only_window`, 17 `plan_sha256` in `test_shipped_plan_keys_v0106`), first 16 hex old to new: hf13_ts1b_x_graft.uma ac534e58...to 02b09fa9...; t3_ts1a_n_dft 78af1daa...to 763efe80...; t4_endo_exo_unmapped gfn2 f2408075...to 458105e4..., uma f4a44692...to 83df7c72...; t4_mapped_selectivity_pruned gfn2 f5c56caf...to 6dd5c988..., uma 31f88e7f...to f3322a2d...; e2e9 t1 gfn2 6ab60da7...to 46a8c483..., uma 3ab318dc...to 5df0d633...; t2 gfn2.gas f28ba0b6...to f08a3630..., gfn2 53c0449d...to ee1bda41..., uma.gas e7e6abbe...to 8f1a1597..., uma 5c78a04f...to a89813ff...; t3 gfn2 8c43918f...to 6fce7041..., uma 31d5ccdc...to b77a64cc...; t5 gfn2 48297895...to 63b18011..., uma 64d7c0ec...to a1e4980e..., crest.uma 0c6e30fa...to 42ddb89d.... Reason: seed geometry in the digest (R31).
- **Stage keys** (`test_seeds_only_window`): default c06b660f to f1440639; fall_through 10810e06 to 0ff81bb0; two_levels 421d581c to 9951bcf1. **Keys column** of `test_shipped_plan_keys_v0106`: 17 entries moved (for example hf13 cfcb612d to 1e8b84d8). Ruling A with conditions (12-23 23:27Z).
- **Snapshots** (7 files in `tests/unit/orchestrator/data/`): sha pins old to new: no_embedding default record 62c6d69a to 1fcb1ab2, default projection 498fd67a to 5412d86c, fallback record f1e44562 to c49beff7, fallback projection d65b06ef to a918f768; plan_compat default fc147e9d to f2595e72, fall_through a4ea6451 to 52ddfee4, two_levels c3bf89c3 to 21fe3ac6. Only leaves differing beyond rel 1e-12 were replaced (131, 28, 135, 30, 28, 30, 42 leaves); the rest keep their old bytes. Moved families: TSn/TSx `g_hartree` (TSn -99.83878141 to -99.83876016, TSx -99.8324073 to -99.8323863), ddG 3.9997985 to 3.9996813, selectivity ratio and fractions, `plan_sha256`, many `stage_keys`. **For the auditor:** in the no_embedding record only, `ts_units[*]/ensemble/dedup_pairing` `n_classes` moved 10 to 16 and `uncertain_atoms` `[]` to `[0,1,4,5]` (atom indices, no coordinates); the geometry change legitimately changes the dedup classes.
- **Provenance caveat.** The compat snapshot was documented as taken under numpy 2.5.5 (no-extras fork); I re-took it under 2.4.6 (extras `.venv`). The compare is at rel 1e-12 and both suites pass, so the fork difference is not visible at that tolerance.

## 3. Input-only, both ways (lead 12-23 23:28Z)

- **Old files, new tree (job `mix2`, exit 0, 514 passed in 33 s, peak RSS 332 MB).** A worktree with my new test tree and the helper patched to read the old 23 files, with the OLD digest, stage-key, keys-column and snapshot pins, over seven modules (`test_seeds_only_window`, `test_shipped_plan_keys_v0106`, `test_no_embedding_plan`, `test_plan_compat_v090`, `test_dump_stability`, `test_plan_digest_pins`, `test_five_tier_harness`): every old pin reproduces byte for byte. The moves are input-only.
- **Old tree, old files (job `s0107-07-old82`, exit 0 after one resubmit on 75):** the 82 modules on pristine Start pass.

## 4. The three never-run modules (`-m xtb`, 23 hidden, one job each)

- `tests/integration/test_seams_selectivity_gfn2.py`: exit 0, 2 passed, 34 s, peak RSS 181 MB.
- `tests/integration/test_seams_ts_gfn2.py`: exit 0, 4 passed, 41 s, peak RSS 180 MB.
- `tests/unit/optimize/test_geometric_worker_gfn2.py`: exit 0, 1 passed, 7 s, peak RSS 157 MB.
No candidate output was written.

## 5. The kept run record

`tests/fixtures/v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json`: sha256 at Start `cfc1b9a617b0c1cd96db8f0beade6d964ee0e6bb20786a24771498ef3991fcf6` equals the numbers file's `original_sha256` (the numbers file stays). The file is removed (`git rm`) and listed in `REMOVED["v0.7.0"]` in `tests/e2e/removed_originals.py` with that sha; `test_old_numbers` (count 94 to 95) refuses a returning copy and passed in every run. Readers at Start: `test_ts_fallback_seed_checks` (switched, below), `removed_originals.py`, `test_review_v070_helpers.py` (writes only its own synthetic copy), the two v0.7.0 json and numbers fixtures, docs and mission text. After: the same minus `test_ts_fallback_seed_checks`; no reader fails with it hidden. `RECORDS_V070` in `tests/unit/review/test_export.py` 3 to 2 and `test_v070_stalls` `len(paths)` 3 to 2 follow from the removal. **Correction to slice 06's `proof/01-guard.md` section 1** (not edited): it lists `test_ts_models` as a reader of this record; it reads `m1_relaxed` (fixture v0.4.0). `m1_relaxed.{xtb,uma}.json` are untouched (slice 08).

## 6. `test_own_plans`: coordinates still never feed the embed (mutation)

Job `s0107-07-mut`, exit 0. Mutation: `smiles=smiles + repr(component.state.coordinates[0])` in the species spec of `run_plan.py`, `PYTHONDONTWRITEBYTECODE=1`, the imported file printed, a control first. Old test on the Start tree: control 1 passed, mutated **1 failed**. New test on the hidden-23 tree: control 1 passed, mutated **1 failed**. `src` was restored with `git checkout` in both throwaway trees; the commit has no `src/` change.

## 7. Deviations and disclosures for the auditor

1. `test_ts_fallback_seed_checks`: the SPEC offered "our structures or a synthetic old-format file". The topology now comes from `data/v070_member1_start.xyz` plus the two forming bonds (1,2) and (3,5), because the stored record is "Liu2013 derived geometry only" and slice 10's FILES.csv lists it.
2. Two redirect scopes I had to fix after a first red run (own setup, not the product): the redirect first applied to `tests/e2e/` too (48 e2e and 4 five_tier failures in `fullsi`/`fullnosi`), then a function-scoped switch ran after a module-scoped fixture (5 setup errors), then the m1 yaml I had repointed broke `test_m1_graft` (yaml restored to its Start bytes; `m1.py` redirects instead). The e2e subprocess in `test_plan_loader_parity` now turns the redirect on.
3. **Coordinate echoes into my terminal** (not into any row, commit or file): a pytest diff of `test_five_tier_harness::test_regeneration_gives_the_committed_plan[t1.gfn2]` echoed a few lines of the committed old plan yaml; a diff in `test_plan_loader_parity` echoed one line of plan coordinates. I did not rerun with `-vv`.
4. `ensure-node` wrote `tests/fixtures/v0.7.0/v070_enum_ethyl_endo_xtb.runrecord.json` into the files of node `eta_rxncat_species_runner`, a path this commit deletes (the SPEC FILES list names it; the globs were skipped by the guard). The `git diff` of `architecture.yml` after `ensure-node` was that one added line: before, the node's `files` ended at `missions/release-0.10.7/slices/05-plans-runs-page/PROOF.md`; after, the same plus that path.
5. Mission and slice `PROGRESS.md` and the slice SPEC task boxes are in the commit; `tests/test_hacf_readme.py` and `docs/ROADMAP.md` stay unstaged.

## 8. Gates (all exit 0)

`uv run --no-sync ruff check .` ("All checks passed!"); `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` (1781 files already formatted); `uv run --no-sync mypy` (116 source files, no issues); `python3 .agents/scripts/hyper_lore.py validate` ("validate: ok"); `python3 tools/publish_scrub.py` (4768 tracked files, 0 violations); the private coordinate scan of the 36 data and test files of the first commit (`scan_coords`, `ref.git` as argument 3, 15128 fingerprint triples from 10 blobs, 36 blobs scanned, no hit; later edits were code only). `hyper_codegraph.py index` ok; `hyper_gates.py mode` interactive; `hypergraph_updater.py --from-diff f9862dc --apply --slice OPR.0.10.7.7 --json` exit 0, 11 nodes marked dirty, unmapped lists only mission files, scratch `.bak` files and `spec/archive`.
