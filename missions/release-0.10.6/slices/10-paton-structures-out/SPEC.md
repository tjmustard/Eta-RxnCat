---
id: OPR.0.10.6.10
slice: 10-paton-structures-out
mission: release-0.10.6
status: active
stage: wip
verified: "2026-12-14 against scaffold (hyper_scope slice create)"
created: "2026-12-14"
intent: "The two Paton 2011 structures and every geometry computed from them leave the current version, because no licence was found for their source (TJ, 2026-12-14); the v0.5.0 record keeps its numbers, and the publish scrub refuses their return."
depends_on: [OPR.0.10.6.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: [tools/publish_scrub.py, tests/withdrawn.sha256, tests/unit/test_publish_scrub.py, "tests/e2e/*.py", "tests/e2e/data/e2e5/**", "tests/fixtures/v0.5.0/t3_n4.*", "tests/candidate_outputs/v0.5.0/t3_n4.*", README.md, CHANGELOG.md, docs/licence-inventory.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the Paton 2011 structures leave the current version

`depends_on`: slice 09 (OPR.0.10.6.9), audited. Start: the commit that compiles this slice, on top of slice 09's close-out `971e3c5`. Node: `eta_rxncat_scaffold` (the scrub, the docs). The
test files and the Tier 3 data map to `eta_rxncat_species_runner`. No `src/` change. CPU only, no engine run.

## Intent

The repository is public, and it holds two structures from the supporting information of Paton, R. S.; Kim, S.; Ross, A. G.; Danishefsky, S. J.;
Houk, K. N. *Angew. Chem. Int. Ed.* **2011**, *50*, 10366-10368, DOI `10.1002/anie.201103998`. No licence was found for that supporting
information (read 2026-12-14, records only). After this slice the current version holds neither structure, nor any geometry computed from one,
and the tests still pass.

**TJ, 2026-12-14:** "A: Replace with our own (Rec)", "B: Plan the rewrite now", "A: Stay public (Rec)". This slice is only the removal of the
Paton files. The replacement and the history rewrite are planned separately.

There is no architect or red-team stage: the slice removes files and adjusts the tests that read them.

### 1. The files that leave

| File | Git blob |
|---|---|
| `tests/e2e/data/e2e5/xyz/TS_N4.xyz` | `b2b8fc6982b1924c03ca9e06a5e18323f214806d` |
| `tests/e2e/data/e2e5/xyz/cyclobutenone.xyz` | `21694025ba2573860c3c4f880f566d07f838d4fd` |
| `tests/fixtures/v0.5.0/t3_n4.uma.json` | `2784a0b42ea6aefcbbad148c2c8a0a8b85f34e7a` |
| `tests/fixtures/v0.5.0/t3_n4.xtb.json` | `209e9173b061c1f3e7094cb3b3f465e8daa515ef` |
| `tests/candidate_outputs/v0.5.0/t3_n4.uma.json` | `2784a0b42ea6aefcbbad148c2c8a0a8b85f34e7a` |
| `tests/candidate_outputs/v0.5.0/t3_n4.xtb.json` | `209e9173b061c1f3e7094cb3b3f465e8daa515ef` |
| `tests/e2e/data/e2e5/t3_n4_unmapped.yaml` | No coordinates, but it can't load without the structures |
| `tests/e2e/test_t3_cyclobutenone.py` | No coordinates. It is the N4 run itself |

**The candidates are complete without reading them.**
- The blob ids find exactly the two copies above.
- The other nine files in the v0.5.0 candidates folder are byte-identical to fixtures that stay. Of those, only `t3_cross_check.json` mentions N4, with numbers and
  no coordinates.
- The N4 case file was read only by the v0.5.0 tests. They write `t3_n4.*`, and no other tracked path has that name.

**Nothing else holds the geometry.** Resolve searched the tracked text files for a structure with the composition C9H10O or C4H4O, outside the
candidates and the files above: 3,747 files, no hit. The same search for TS1a_n's composition finds it in 45 files as JSON or YAML
states and in 10 as XYZ rows, so the search works.

### 2. What stays

- **The record:** `docs/prd/v0.5.0/ACCEPTANCE_RESULT.json` and `tests/fixtures/v0.5.0/t3_cross_check.json`, unchanged. They hold energies,
  verdicts, sha256s, and a few distances and RMSDs as numbers, but no coordinates.
- **`SOURCES.md`:** the citation, the printed energies, the sha256s and the N4 reference (22.569 kcal/mol at 1 M).
- **The README's v0.5.0 claims.** They say what v0.5.0 reported, and the record still shows it.

### 3. The prototype

`<planning>/v0.10.6-paton/prototype.patch` (the lead's drafts folder; sha256
`ce2ba9a9a9faf8a874bb8a519b9bca595ac801b28f4fa77d21403daeadda13ab`) holds every edit below. It was made at `92ec3ff` and still applies at
`971e3c5`. It holds no coordinates: the eight deletions aren't in it. Read it as a worked example, apply it if it still fits, and own the result.

| File | Change |
|---|---|
| `tests/withdrawn.sha256` (new) | The guard's list: the six paths with their sha256s, and three comment lines that say why |
| `tools/publish_scrub.py` | Reads `withdrawn.sha256` as it reads `si.sha256` |
| `tests/unit/test_publish_scrub.py` | The four `si.sha256` tests run for both names; one test checks the list itself |
| `tests/e2e/acceptance_record_v050.py` | `WITHDRAWN`: the four names. Their hashes stay, they are marked `withdrawn`, and one that is back is refused |
| `tests/e2e/test_acceptance_record_v050.py` | The test that copies the fixtures skips the two; a new test for the refusal |
| `tests/e2e/fixtures.py`, `test_t3_inputs.py`, `test_t3_gated_on.py`, `test_t3_cross_check.py`, `test_t3_reproducibility.py` | The N4 entries go. Three small tests keep what can be kept (below) |
| `tests/e2e/data/e2e5/SOURCES.md`, `CHANGELOG.md` (`[Unreleased]`), `README.md` (the reference's "Used for"), `docs/licence-inventory.md` (a row) | What was withdrawn, when and why, and that the old tags still hold it |

### 4. The coverage that is lost

| Test | Cases lost | What is no longer checked |
|---|---|---|
| `test_t3_cyclobutenone.py` | 2 (xtb, UMA), run by hand | The only N4 search, barrier and regression |
| `test_t3_reproducibility.py` | 2, run by hand | N4 run to run |
| `test_t3_cross_check.py` | 2, run by hand | N4 against geomeTRIC |
| `test_t3_inputs.py`, per file | 6 | sha256, `SOURCES.md` row, formula and connectivity of the two files |
| `test_t3_inputs.py`, per case | 5 | N4's forming distances, active set, barrier reference, window and atom balance |
| `test_t3_gated_on.py` | 2 | The N4 text through the case file |

**Kept in another form:** the two `SOURCES.md` rows, N4's reference from the printed energies, and the N4 `gated_on` text against the record.

**The real loss:** N4 is the only Tier 3 case with an oxygen, and the only one whose two forming bonds differ (2.166 and 2.309 Å). The other
cases are symmetric. The v0.5.0 acceptance can't be rerun in full from this version, because its record needs all five cases. Both come back only
with our own structure.

## 1. The Confidence Mandate

**Score: 9/10.** Measured on the prototype, in throwaway worktrees at `92ec3ff`:

| Check | Result |
|---|---|
| `publish_scrub.py`, ruff, the format check, mypy, `hyper_lore.py validate` | all clean |
| A withdrawn file put back, five ways: two at their own paths (one a candidate), three under other names, all four contents covered | the scrub exits 1 each time, with the category |
| The four blob ids after the removal | none left |

**Not measured: the test suite.** Resolve's run was still waiting for the host line when this slice was compiled. The list of affected tests comes
from reading the code, so the builder's suites are its first full check. A test that fails outside section 4 is a stop (mini-requirement 6).

## Mini-requirements

1. **The eight files are gone from the tree,** and `git ls-tree -r HEAD` shows none of the four blob ids on any path, the candidates included.
   That command prints paths and ids, never contents.
2. **The guard refuses a return,** in the tree check, in `--range` and in the pre-push check:
   - one of the six paths with any content: `external_si_path`;
   - one of the four contents under any name: `external_si_content`.

   Neither can be baselined. The list has no coordinates. GitHub runs the tree check through `test_real_tree_passes_check`.
3. **The guard is a separate file name.** An `si.sha256` would change how shipped plans resolve their files in `e2e5/xyz`.
4. **The v0.5.0 record is byte-identical,** and its tests still pass. A withdrawn file that is back makes `promotion_evidence` raise and the
   transcription check fail.
5. **The texts are true.** They say that no licence was found, not that the files are unlicensed for certain or that a rule was broken. They say
   that the tags v0.5.0 to v0.10.6 still hold the files.
6. **No test is skipped, and none is lost beyond section 4.** If another test fails, stop and tell the lead.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha; check the patch's sha256.
- [x] Record the blob-id check before the removal: six paths.
- [x] `git rm` the eight files. `git rm` doesn't read the candidates. If the permission rules refuse it for the candidates folder, stop and
  tell the lead: the operator removes those two. Don't reword the command to get past the rule.
- [x] The edits in section 3.
- [ ] The guard check under "Proof contract", in a throwaway worktree that is removed afterwards.
- [ ] Stage named files, then the gates below. Suites go through the host line at 4096 MiB (SR-2).
- [ ] Commit; updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

**For the audit:** `tests/withdrawn.sha256` maps to no ledger node. Map it to `eta_rxncat_scaffold`, beside the scrub.

## 4. The Negative Space (Constraints)

- **DO NOT** open the Paton files, or print, log or commit a coordinate. `git show` and `git diff` of the removal print the old contents: use
  `--stat` or `--name-status`.
- **DO NOT** read `tests/candidate_outputs/`.
- **DO NOT** add a replacement structure or run a TS search. That is the v0.10.7 plan.
- **DO NOT** touch the Liu, Cheong, CPA or Ru files.
- **DO NOT** rewrite history, move a tag, run `git gc` or expire a reflog.
- **DO NOT** change `src/`, a plan, a digest, a window, a stored run, or any file under `docs/prd/` or an older mission.
- **DO NOT** skip, xfail or deselect a test. **DO NOT** raise the scrub baseline.
- **DO NOT** push.

## Proof contract

- [ ] The blob-id check before (six paths) and after (none).
- [ ] `git diff --name-status <Start>..HEAD`: the eight deletions, the one new file, and the edits in section 3. Nothing under `src/`, `docs/prd/`
  or `tests/e2e/data/*/*.plan.yaml`.
- [ ] The guard, in a throwaway worktree: put one file back at its path, then the same file under another name. The scrub exits 1 each time, with
  the category. The unit tests cover `--range` for both list names.
- [ ] **The no-extras suite, as GitHub runs it** (`uv sync --frozen` into a scratch environment, `ETA_RXNCAT_SI_DIR` unset). Command, exit, totals.
- [ ] **The main environment's suite,** with `ETA_RXNCAT_SI_DIR` set. Command, exit, totals, and 0 Ir and NHC skips.
- [ ] The test count against the Start commit, explained by section 4 and the new tests.
- [ ] ruff, the ruff format oracle, mypy and the scrub, each with command and exit. `hyper_lore.py validate`: ADR-0037 and ADR-0040 name two of the
  removed files as anchors, and it still says ok.

**The final gate is the lead's:** GitHub green on the branch, then main.

## Source material

- `tests/e2e/data/e2e5/SOURCES.md`, the v0.5.0 acceptance record, ADR-0099 (external SI).
- `missions/release-0.10.6/slices/07-ir-external-si/SPEC.md`: the same kind of removal, for Ir.

## Intent visual

N/A. Files leave; a list guards them.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 09 (OPR.0.10.6.9), audited (`971e3c5`).
