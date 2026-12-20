---
id: OPR.0.10.7.1
slice: 01-candidates-out
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-20 against scaffold (hyper_scope slice create)"
created: "2026-12-20"
intent: "The 1,122 unopened candidate files and the 161 proof screenshots leave the current version by name, the five proofs that named the screenshots say so in one line each, and the v0.4.0 record script loses its route to the old candidate commits."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: ["tests/candidate_outputs/**", "missions/release-0.7.0/slices/*/proof/m12/**", "missions/release-0.8.0/slices/12-network-view/proof/m12/**", missions/release-0.7.0/slices/09-view-components/PROOF.md, missions/release-0.7.0/slices/13-review-bundle-and-record/PROOF.md, missions/release-0.7.0/slices/16-review-dispositions/PROOF.md, missions/release-0.7.0/slices/18-rereview-bundle/PROOF.md, missions/release-0.8.0/slices/12-network-view/PROOF.md, tests/e2e/acceptance_record_v040.py, tests/e2e/test_accept_v040.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the old candidate files and the proof screenshots leave

`depends_on`: none in this mission. Start: the commit that compiles this mission, on main after v0.10.6's slice 10. Node: `eta_rxncat_scaffold`. No `src/` change. CPU only, no engine run.

## Intent

1,122 candidate files and 161 screenshots leave the current version. Many show structures from Liu 2013, Cheong 2004 or Falcone 2021 (CPA), and nobody may open the candidates to tell which. So they all go, by name.

TJ approved this on 2026-12-14 with the plan: "A: Yes, build as planned (Rec)". Its section 7 says "Remove them all". What was promoted is in `tests/fixtures/` and isn't touched here.

### 1. What leaves

| Files | Count | Rule |
|---|---|---|
| `tests/candidate_outputs/v0.3.0/` to `v0.10.0/` | 1,013 | Every file |
| `tests/candidate_outputs/v0.10.1/` | 29 | Every file |
| `tests/candidate_outputs/v0.10.4/cpa-*` | 80 | Only these. The other 117 files in `v0.10.4/` stay |
| `missions/**/proof/m12/**/*.png` | 161 | All PNGs under `missions/`, in the five slices of section 2 |
| **Total** | **1,283** | |

`.gitkeep`, `v0.10.5/`, `v0.10.6/` and the rest of `v0.10.4/` stay.

**Make the lists from names only:** `git ls-tree -r --name-only HEAD`, filtered by the rules above. The counts must match the table before anything is removed. A different count is a stop.

**Who removes the candidates.**
- `git rm` doesn't open a file. Still, the rig's permission settings deny reading and editing this folder, and resolve's own trial in a private clone was refused, with no reason given.
- Run the command once, as written in the task list. If it's refused, **stop and tell the lead: the operator runs that one command.** Don't reword it, split it or use another tool.

### 2. The proofs that name the screenshots

Each of these files gains one line at its end. Nothing else in an older mission changes, and this is the only exception to "never touch older missions".

- `missions/release-0.7.0/slices/09-view-components/PROOF.md`
- `missions/release-0.7.0/slices/13-review-bundle-and-record/PROOF.md`
- `missions/release-0.7.0/slices/16-review-dispositions/PROOF.md`
- `missions/release-0.7.0/slices/18-rereview-bundle/PROOF.md`
- `missions/release-0.8.0/slices/12-network-view/PROOF.md`

The line, with the slice's own number of files:

> 2026-12-14: the <n> screenshots in `proof/m12/` were removed unopened, because some may show structures that can't be shared. The drivers and the text results stay.

The counts are 38, 52, 46, 22 and 3. The other files in `proof/m12/` (drivers, `checks.txt`, text output) stay.

### 3. `acceptance_record_v040.py`

It can rebuild the v0.4.0 record by looking up two old commits, one of them for the v0.4.0 candidates. Remove that route:
- `promotion_evidence`, `PROMOTION_COMMIT`, `CANDIDATES_COMMIT`, `PROMOTED_FILES` and `TJ_PROMOTION`;
- the `merge` command in `main`, which is their only caller;
- the lines about that command in the module's docstring, and the mention of it in `test_accept_v040.py`'s docstring.

**Why now.** This slice doesn't break it, because it reads the two commits and not the folder. The history rewrite would: those commits get new ids. No test calls `promotion_evidence` or the command (searched), and the record already holds the result.

**`merge_runs` stays**, because two tests call it. So do the `suite` command, `check`, `record_verdict` and `pytest_counts`.

## Covers

US1, US3

## 1. The Confidence Mandate

**Score: 9/10.**

- The counts were taken from `git ls-tree` at `2d4e405`, with Paton's two candidates subtracted.
- Nothing that GitHub runs opens the folder. Resolve and the red team each searched `tests/` and `tools/`. The modules that name it only write there, or compare the path as text.
- No test or document outside the five slices names a screenshot.

**Not measured:** the test suite after the removal. The builder's suite is the first full check, and a failing test is a stop.

## Mini-requirements

1. `git ls-tree -r --name-only HEAD` lists none of the 1,283 files. Every other file in `tests/candidate_outputs/` is still there with the same blob id.
2. The five `PROOF.md` files differ from the Start commit by one added line each.
3. `acceptance_record_v040.py` has no route that looks up a commit. `docs/prd/v0.4.0/ACCEPTANCE_RESULT.json` is byte-identical.
4. The suite's passed, skipped and deselected counts equal the Start commit's, in both states (with and without `ETA_RXNCAT_SI_DIR`).
5. `CHANGELOG.md`, `[Unreleased]`, "Removed": one entry that says what left, when and why, and that the old tags still hold the files **as of this date**.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha and the suite counts there.
- [x] Write both lists to your scratch folder and check the counts.
- [x] `git rm -q --pathspec-from-file=<candidate list>`, then the same for the screenshot list.
- [x] The five lines, `acceptance_record_v040.py`, the docstring, the CHANGELOG entry.
- [ ] Stage named files, then both suites through the host line at 4096 MiB (SR-2), and the gates below.
- [ ] Commit; updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** open, copy, hash or print a candidate or a screenshot. `git show` and `git diff` of the removal print old contents: use `--stat` or `--name-status`.
- **DO NOT** get past a refused command in any way.
- **DO NOT** remove anything in `tests/fixtures/`.
- **DO NOT** list these files in `tests/withdrawn.sha256`. That needs their sha256, and so their contents. The private guard takes them by path (slice 02).
- **DO NOT** change an ADR, an `ACCEPTANCE_RESULT.json`, `src/` or any other file of an older mission.
- **DO NOT** raise the scrub baseline. Entries for files that are gone do no harm.
- **DO NOT** rewrite history, move a tag, run `git gc` or expire a reflog.

## Proof contract

- [ ] Both lists' counts, by folder, before the removal.
- [ ] Who ran the removal of the candidates: the builder, or the operator after a refusal.
- [ ] `git diff --name-status <Start>..HEAD`, summarised: 1,283 deletions and the edited files by name. Nothing else.
- [ ] The candidates that stay: their number, and that their blob ids are unchanged (`git ls-tree`, compared before and after).
- [ ] **The no-extras suite as GitHub runs it** (`uv sync --frozen` into a scratch environment, `ETA_RXNCAT_SI_DIR` unset): command, exit, totals.
- [ ] **The main environment's suite,** with `ETA_RXNCAT_SI_DIR` set: command, exit, totals, 0 Ir and NHC skips.
- [ ] ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

**The final gate is the lead's:** GitHub green on the branch, then main.

## Source material

- The plan TJ approved (`<planning>/v0.10.7-own-structures/OWN_STRUCTURES.md`, sections 4 and 7).
- ADR-0027 says how candidates are committed and who may read them. It doesn't say that they must be kept, so this removal doesn't contradict it.
- `missions/release-0.10.6/slices/10-paton-structures-out/SPEC.md`, which removed two candidates the same way.

## Intent visual

N/A. Files leave.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- None in this mission. v0.10.6's slice 10 is on main.
