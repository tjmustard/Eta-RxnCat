---
slice: OPR.0.10.0.8
candidate_sha: dbad801
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0; pytest
  4571 (extras) and 4568 (no extras) passed via the host line; PM11 reproduced
  from the 11 fixtures; 619 committed audits all intact; scrub 0"
---

# Execute proof: OPR.0.10.0.8 structure identity allows H relabelling

Builder record, not a QA verdict. `Start` is `8dc2f4c`; the code commit is `dbad801`. The task ticks,
field note, progress rows and ledger flags follow in the closing commit. No push, no tag. `<home>`
stands for the home directory, `<tmp>` for the seat's disk scratch.

Test files: `tests/unit/orchestrator/test_h_relabel.py` (T), `tests/unit/review/test_h_relabel_export.py`
(E), `tests/unit/test_dump_stability.py` (D). The three together: 168 passed in each numpy fork
(2.4.6 and 2.5.5), exit 0.

## 1. `same_chemistry` (requirement 1)

`orchestrator/topology_audit.py`. T: `test_equal_bonds_are_exact_with_the_identity_permutation`,
`test_a_methyl_receiving_two_foreign_h_takes_its_missing_labels_in_order`
(pairs `(2,5) (3,6) (5,2) (6,3)`), `test_each_reason_is_closed_and_moves_nothing` (7 cases, the four
reasons), `test_a_protected_h_that_stays_keeps_its_label`,
`test_a_forming_bond_h_is_never_relabelled`, `test_ignored_pairs_are_left_out_of_both_graphs`.

## 2. The sites (requirement 2)

All on the TS1a_n stub, swapping H14 (on C6) with H16 (on C7):

| Case | Seen | Test (T) |
|---|---|---|
| sample TS swapped, `seed_checks` off and on | merged into the seed, `h_relabel`, RMSD 0 | `test_a_sample_with_swapped_h_merges_into_the_seed` |
| H14 active | `connectivity_changed` / `bond_changed:ts`, `protected_h_moved` | `..._of_a_protected_h_keeps_todays_code` |
| H14 on a third forming bond `(2, 14)` | the same two codes, `protected_h_moved` | `..._of_a_forming_bond_h_keeps_todays_code` |
| swap at pre-relax, `seed_checks` | accepted; the search got the unpermuted state; `ts_opt` and pre-relax keys equal the unchecked run's | `test_a_swap_at_pre_relax_is_accepted_...` |
| protected swap at pre-relax | `bond_changed:pre_relax` | `test_a_protected_swap_at_pre_relax_is_still_excluded` |
| seed TS swapped | accepted, `seed_identity_rule: h_relabel` | `test_the_seed_check_accepts_and_records_a_relabel` |
| protected seed swap | `seed:bond_changed:ts` | `test_the_seed_check_refuses_a_protected_swap_...` |
| refinement of a relabelled member | merges again (RMSD 0); opt-level seed graph taken from the relabelled start | `test_refinement_relabels_before_its_face_and_merge` |

## 3. PM11 from the committed fixtures (requirements 3, 6)

Reference O_13 s7 (resp. N_Anti_12 s8); forming C11-O13 / C8-N10; `permutations_and_atoms` and
`min_rmsds` as the dedup uses them. Printed by `<tmp>/exec0100-08-pm11.py`, exit 0:

| Sample | Rule | Pairs | RMSD after (A) | RMSD before (A) | Face equal |
|---|---|---|---|---|---|
| O_13 s2 | `h_relabel` | (3,23) (23,3) | 0.00000 | 0.71659 | yes |
| O_13 s6 | `h_relabel` | (2,23) (23,2) | 1.87538 | 1.89058 | yes |
| O_13 s10 | `h_relabel` | (4,24) (24,4) | 0.00004 | 0.85904 | yes |
| O_13 s7 | `exact` | none | 0.00000 | 0.00000 | yes |
| O_13 s4 | `h_count_differs` | | | | |
| O_13 s8 | `heavy_bonds_differ` | | | | |
| N_Anti_12 s8 | `exact` | none | 0.00000 | 0.00000 | yes |
| N_Anti_12 s3 | `h_count_differs` | | | | |
| N_Anti_12 s4, s7, s9 | `heavy_bonds_differ` | | | | |

Same as the SPEC's table. Tests: `test_pm11_accepts_and_rejects` (11),
`test_pm11_dedup_and_face_after_relabelling` (3).

## 4. Records (requirement 4)

- Fake-engine record: the merge dumps `"identity_rule": "h_relabel", "h_relabel": [[14, 16], [16, 14]]`;
  its seed member dumps neither key (`test_a_sample_with_swapped_h_merges_into_the_seed`).
- RunData excerpt (E, a relabel written onto the toy run's seed check):
  `{"accepted_h_relabel": [[0, 1], [1, 0]], "kind": "member", "sample_index": 0, "source": "seed",
  "template_id": "TSn1", "weight_fraction": 1.0, ...}`.
- Bundle: the index table gains "TS identity" and the block label gains `H relabel (label←found)`,
  only when some sample was relabelled (E).
- Omission and bytes: D `test_exact_identity_fields_are_never_dumped`; every committed
  record re-dumps byte-equal (D, unchanged tests).
- Schema regenerated: `python -m eta_rxncat.review.schema`, exit 0; `CHANGES` gains one row.

## 5. Topology audit (requirement 5)

T: `test_a_minimum_with_a_swapped_methyl_h_stays_intact`, `test_a_proton_shift_still_fails`,
`test_an_active_h_that_moved_is_still_a_change`.

No committed fixture's audit changed: a walk of every JSON under `tests/fixtures`, `tests/e2e/data`
and `tests/unit` found 619 audit objects and none with `intact_bool: false`. The amendment can only
turn a non-intact audit intact.

## 6. Fixtures (requirement 6)

`tests/data/ts_h_relabel/`: 11 XYZ files and `SOURCES.md`, which lists each sha256, verdict and note.
`<tmp>/s08_fixtures.py`: inventory sha256 checked, symbols equal, max |delta| = 0.
`test_the_fixtures_are_the_recorded_files` checks each file against its row.

## Commands

| Command | Exit | Seen |
|---|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 | `index: ok` |
| `python3 <tmp>/s08_fixtures.py` | 0 | 11 files, max delta 0.0 |
| `uv run --no-sync python -m eta_rxncat.review.schema` | 0 | schema written |
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1211 files |
| `uv run --no-sync mypy` | 0 | 105 source files |
| `uv run --no-sync pytest tests/unit/orchestrator` | 1 | 690 passed, 1 failed (the old no-detail assertion, deviation 2) |
| `uv export --frozen --no-hashes --no-emit-project --all-groups`, `uv venv`, `uv pip install -r`, `uv pip install --no-deps -e .` into `<tmp>/exec0100-08-venv` | 0 | numpy 2.5.5; main `.venv` stays 2.4.6 |
| host job `exec0100-08-extras` (`pytest -p no:cacheprovider -q`) | 0 | numpy 2.4.6; 4571 passed, 1 skipped, 248 deselected |
| host job `exec0100-08-noextras` | 0 | numpy 2.5.5; 4568 passed, 4 skipped, 248 deselected |
| `python3 tools/publish_scrub.py` (files staged) | 0 | 3387 tracked files, 0 violations |

Host line command: `python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job
<name> --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <tmp>/exec0100-08-suite.sh <label>
<repo> <python> 3000`. First step in the slot is the blocking host check (passed both times). Both
jobs ran on the first attempt.

**After the full suites**, one test was added to T
(`test_the_same_swap_of_a_forming_bond_h_keeps_todays_code`, 2 cases) with an optional `forming`
argument on the file's `run` helper. No source file changed. The three new/changed test files were
rerun in both forks (168 passed each); the full suites were not rerun.

## Deviations and judgment calls for the audit

1. **Refinement relabels too** (`orchestrator/refine.py`; not one of the sites (a)-(c)). Without it a
   newly admitted member could fail its refined node `face_mismatch`, or two members of one shape
   would both be summed (requirement 3 names the face and merge steps). Refinement excludes nothing
   new: a non-relabel difference is handled as before.
2. **One old assertion amended:** `test_without_seed_checks_nothing_is_checked` asserted that a
   `connectivity_changed` exclusion has no detail. The SPEC puts the closed reason there, so such an
   exclusion now carries `detail` (`check: bond_changed`, the bond lists, `identity_reason`), and the
   export shows those bonds on its row.
3. **`ts_fallback.py`'s `seed:bond_changed:pre_relax` check is unchanged.** It is not among the
   SPEC's sites, though the Intent says "every TS identity comparison". It is exact-only.
4. **Protected atoms** are the forming-bond atoms and the seed's `active_atom_indices` (the
   template's active core), not slice 03's larger frozen set that the runner's `core_indices`
   argument now carries.
5. **The seed is not relabelled** at (c): it is recorded, and samples are compared with the seed's own
   perceived graph. Its face against `expected_face` is therefore on its own labels.
6. **A relabelled audit** reports the relabelled structure: its changes, counts and fragments are
   those after relabelling (allowed forming pairs stay listed), so `intact_bool` keeps its meaning
   and the record's validator is unchanged. The pairs say what moved.
7. A sample accepted by relabelling and then excluded (face, orientation, gate, `outside_window`)
   records no identity: the SPEC names members, merges and the seed.
8. `same_chemistry` also gives `h_not_single_parent` when the H-H pairs differ (the perceiver cannot
   produce it for an H with a heavy neighbour).
9. The bundle's identity column is added to the index table, and only when some sample was relabelled.
10. No CHANGELOG, README or ADR text edit. ADR-0085 stays PROPOSED; the updater's lore hook marked it
    `stale: impact` and that write is committed as it stands.
