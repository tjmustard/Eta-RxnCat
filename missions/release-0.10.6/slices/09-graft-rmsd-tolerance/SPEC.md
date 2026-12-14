---
id: OPR.0.10.6.9
slice: 09-graft-rmsd-tolerance
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-14 against scaffold (hyper_scope slice create)"
created: "2026-12-14"
intent: "The tests allow 1e-9 A on the graft's alignment RMSD and on no other new value (TJ, 2026-12-14), so GitHub's tests pass whichever machine runs them; no product code, plan, digest or stage key changes."
depends_on: [OPR.0.10.6.5]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [tests/json_close.py, tests/unit/utils/test_json_close.py, tests/e2e/test_plans_e2e8.py, tests/e2e/test_v080_tier4_hf13.py, tests/unit/test_five_tier_harness.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the tests allow 1e-9 Å on the graft's alignment RMSD

`depends_on`: slice 05 (OPR.0.10.6.5), audited. Start: `147a9ea`, which is also `main` and the tag `v0.10.6`. Node: `eta_rxncat_scaffold`.
The test files also map to `eta_rxncat_species_runner` and `eta_rxncat_hw_probe`. No product code changes. CPU only, no engine run.

## Intent

GitHub's tests fail on some GitHub machines and pass on others, for the same commit. On `147a9ea` the first runs on main and on the tag gave
12 failed, 5,897 passed. A rerun of main with no change gave 5,909 passed.

All 12 failures compare one number, the TS1b_x graft's `metadata.alignment_rmsd_angstrom`:

| Where | Value |
|---|---|
| Committed plans, and the dev host | 0.08982400052411212 |
| The failing GitHub machines | 0.08982400052411216 (3 ULP higher) |

**The likely cause** is the processor's rounding in `superpose` (`np.linalg.eigh`, then matrix products). It isn't proven, and it doesn't
reproduce on the dev host under six BLAS kernel settings. v0.10.4's slice 16 (OPR.0.10.4.16) fixed the same effect for the graft's
coordinates, and left this number exact.

**TJ, 2026-12-14: "A: Yes, fix on main now (Rec)".**
- 1e-9 Å on this one number only, the grafting case's alignment RMSD.
- Test files only. Product code and results don't change.
- The branch is pushed first. Main moves only after GitHub's tests pass on the branch. The tag `v0.10.6` doesn't move.

There is no architect or red-team stage, as for slice 16: the fix is test-only and TJ specified it.

### Files

| File | Change |
|---|---|
| `tests/json_close.py` | The tolerance, in `assert_json_close_coords` and `assert_plan_text_close`; their docstrings |
| `tests/unit/utils/test_json_close.py` | The helper tests below |
| `tests/e2e/test_plans_e2e8.py`, `tests/e2e/test_v080_tier4_hf13.py`, `tests/unit/test_five_tier_harness.py` | Comments and docstrings only, where they say that coordinates are the only tolerant values |

### No second number is hidden

Each test stops at its first difference, so GitHub's log can't show whether another float moves too. Resolve checked at `147a9ea`: it moved
everything `superpose` returns by about 1e-6, rebuilt the six committed plans, and compared every value.

| Plans | Floats that moved | Covered |
|---|---|---|
| `hf13_ts1b_x_graft.uma`, `t4_mapped_selectivity_pruned.gfn2`, `t4_mapped_selectivity_pruned.uma` | 19 in each, all in TS1b_x's start | 18 are the coordinates of atoms 15 to 20, covered since slice 16. The 19th is the RMSD, covered by this slice |
| `t4_endo_exo_unmapped.gfn2`, `t4_endo_exo_unmapped.uma`, `t3_ts1a_n_dft` | 0 | — |

The 19, unrounded and the same in all three plans:

| Atom | x | y | z |
|---|---|---|---|
| 15 | 1.3681904430750516 | -0.781535516209839 | 0.9418057187043827 |
| 16 | 1.3668682980412552 | 0.7815180019325216 | 0.9418849354921961 |
| 17 | 2.2814173228735686 | -1.2377120477024035 | 1.3373357843869793 |
| 18 | 0.5034254702275002 | -1.2396555346004032 | 1.4324955792158915 |
| 19 | 0.5004779825077211 | 1.2376892873751746 | 1.4315786910346797 |
| 20 | 2.2785845936178672 | 1.2396327614193572 | 1.3385878624329726 |

RMSD: 0.08982400052411212.

The mapped plans hold other unrounded floats, in TS1b_n's start. They are read from a fixture file, not computed, so they can't move.

### The 12 tests

| Test | Cases |
|---|---|
| `tests/e2e/test_plans_e2e8.py::test_regeneration_gives_the_committed_bytes` | `hf13_ts1b_x_graft.uma`, `t4_mapped_selectivity_pruned.gfn2`, `t4_mapped_selectivity_pruned.uma` |
| `tests/e2e/test_plans_e2e8.py::test_plan_loads_binds_and_round_trips` | the same three |
| `tests/e2e/test_plans_e2e8.py::test_mapped_plan_first_stage_keys_equal_the_harness` | `gfn2`, `uma` |
| `tests/e2e/test_plans_e2e8.py::test_hf13_plan_first_stage_keys_equal_the_harness` | — |
| `tests/e2e/test_v080_tier4_hf13.py::test_hf13_plan_without_starts_is_the_committed_plan` | — |
| `tests/unit/test_five_tier_harness.py::test_with_the_pure_graft_the_plans_are_the_committed_yaml` | `gfn2`, `uma` |

They already call the two helpers, so no test body changes. The stage-key tests fail in the check that comes before the keys; the keys
are computed from the committed plan's own start and stay exact.

## 1. The Confidence Mandate

**Score: 9/10.** Resolve tried a prototype of the helper at `147a9ea`, with the comparisons the 12 tests make (text, JSON and start, on the
three graft plans), called directly:

| Change to `superpose`'s output | Old helper | Prototype |
|---|---|---|
| RMSD +3 ULP: gives GitHub's 0.08982400052411216 exactly | all 9 comparisons fail, on the RMSD | pass |
| RMSD −3 ULP; RMSD +3 ULP with every grafted coordinate +2 ULP | all 9 fail | pass |
| RMSD +2e-9 Å | all 9 fail | all 9 fail |
| none, and the three plans without the graft under every change | pass | pass |

Residual: the pytest files themselves weren't run with the prototype (the host line was busy), so the builder's mutation table is the first
full run. And the failing processor can't be had here: only GitHub can show the end result.

## Mini-requirements

1. **The tolerance reaches one field.** Add `RMSD_ABS_TOL = 1e-9` (Å, absolute, relative 0) beside `COORD_ABS_TOL`.
   - **JSON helper:** it applies to a float whose key is `alignment_rmsd_angstrom` and whose direct parent key is `metadata`. The plan dump
     has it at `…state.metadata.…`, a bare state dump at `$.metadata.…`; both count.
   - **Text helper:** it applies when both lines have exactly the form `<indent>metadata: {alignment_rmsd_angstrom: <number>}`, with the same
     indent. Any other line stays byte-exact, so a `metadata` line with a second key gets no tolerance.
   - Write the check as `not abs(a - b) <= RMSD_ABS_TOL`, so a NaN fails.
   - The failure still names the JSON path or the line.
2. **Every other float stays exact,** any other float in `metadata` included. The coordinate rule doesn't change.
3. **The docstrings are true again.** `COORD_ABS_TOL`, `RMSD_ABS_TOL`, both helpers, and the comments in the three test files say what is
   tolerant now: the coordinates (TJ, 2026-12-09) and this RMSD (TJ, 2026-12-14). Nothing else.
4. **Helper tests, for both helpers:**

   | Change | Result |
   |---|---|
   | The RMSD by 1, 2 and 3 ULP, up and down | passes |
   | The RMSD by 2e-9, up and down | fails, and names the path or the line |
   | The RMSD against NaN (JSON helper) | fails |
   | 1 ULP on another float in `metadata` | fails |
   | 1 ULP on `conv_tol` | fails |
   | 1 ULP on an `alignment_rmsd_angstrom` outside `metadata`: at the top level, and one level deeper (`metadata.x.alignment_rmsd_angstrom`) | fails |
   | Text: 1 ULP on the RMSD in a `metadata` line with a second key; the RMSD line with another indent | fails |

   The existing helper tests pass unedited.
5. **The mutation proof,** in a throwaway worktree, uncommitted. Change `rmsd` right after `superpose` computes it
   (`src/eta_rxncat/mapping/align.py`), then run the three test files that hold the 12.

   | Helper | Change at the source | The 12 tests |
   |---|---|---|
   | old (`147a9ea`) | +3 ULP | all 12 fail, and nothing else in the three files does |
   | new | +3 ULP, and −3 ULP | pass |
   | new | +3 ULP, and 2 ULP on every number that `Superposition.apply` returns, which is what a real processor does | pass |
   | new | +2e-9 Å | all 12 fail, each on the RMSD |
   | new | none (control) | pass |

   `eta_rxncat.mapping.graft` is a function on the package, not the module, so edit the file instead of patching the name. Set
   `PYTHONDONTWRITEBYTECODE=1` and print the `align.py` path and the RMSD in each run.
6. **If any other float moves, or a 13th test fails, stop and tell the lead.** Don't widen anything.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; record the Start sha.
- [ ] The helper tests first: the passing ones fail on the old helper.
- [ ] The helper, its docstrings, and the comments in the three test files.
- [ ] The mutation table, in a worktree that is removed afterwards.
- [ ] The gates below. Suites and mutation runs go through the host line at 4096 MiB (SR-2).
- [ ] Commit named files; updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** change `src/`, `ci.yml`, a plan, a fixture, a digest, `tests/e2e/plans.py` or a stored run.
- **DO NOT** make a stage-key comparison tolerant, or change a test body in the three files.
- **DO NOT** skip, xfail or deselect a test.
- **DO NOT** raise either tolerance, add a relative one, or round the number in the product.
- **DO NOT** push, tag, or touch the tag `v0.10.6`. No CHANGELOG entry: nothing a user runs changes.

## Proof contract

- [ ] `git diff --stat 147a9ea -- src .github tests/fixtures tests/e2e/data tests/e2e/plans.py` is empty.
- [ ] The three test files have the same syntax tree as at `147a9ea` once docstrings are removed (`ast`).
- [ ] Each helper test: its name and result.
- [ ] The mutation table, with the 12 names and the failing assertion of each.
- [ ] **The no-extras suite, as GitHub runs it:** `uv sync --frozen` into a scratch environment (numpy 2.5.5, print it), `ETA_RXNCAT_SI_DIR`
  unset. Command, exit, totals.
- [ ] **The main environment's suite** (numpy 2.4.6), with `ETA_RXNCAT_SI_DIR` set. Command, exit, totals, and the number of Ir and NHC skips,
  which is 0. Don't hide the GPU from it.
- [ ] ruff, the ruff format oracle, mypy and the scrub, each with command and exit.

**The final gate is the lead's, not the audit's:** GitHub green on the branch, then main. The lead records the run id and how long its tests
took, because the failing machines took about 20 minutes and the passing ones about 32. One green run can be luck, so the mutation table
carries the weight.

## Source material

- `missions/release-0.10.4/slices/16-ci-green/SPEC.md`: the coordinate tolerance and the stage-key decision.
- `src/eta_rxncat/mapping/align.py` (`superpose`, `Superposition.apply`) and `graft.py` (read only).

## Intent visual

N/A. One test tolerance.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 05 (OPR.0.10.6.5), audited: the released v0.10.6.
