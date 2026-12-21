---
id: OPR.0.10.7.10
slice: 10-rest-out-guards
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "The current version holds no structure from Liu 2013, Cheong 2004, Paton 2011 or Falcone 2021 and nothing calculated from one, a whole-tree scan shows it, and the scrub and the private guard refuse a return."
depends_on: [OPR.0.10.7.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: compiled
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: ["tests/e2e/data/e2e5/xyz/**", "tests/e2e/data/e2e9/xyz/**", "tests/fixtures/**", tests/withdrawn.sha256, tests/unit/test_publish_scrub.py, tests/unit/test_dump_stability.py, missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/excluded-samples.xyz.txt, missions/release-0.10.4/slices/16-ci-green/SPEC.md, missions/release-0.10.6/slices/09-graft-rmsd-tolerance/SPEC.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the rest leaves, the guards are complete, and the end check runs

`depends_on`: slice 09 (OPR.0.10.7.9), audited. Node: `eta_rxncat_scaffold` (the scrub's list); the fixtures map to `eta_rxncat_species_runner`. No `src/` change. CPU only.

## Intent

After this slice the current version holds no structure from Liu 2013, Cheong 2004, Paton 2011 or Falcone 2021, and nothing calculated from one. A scan of the whole tree shows it, and two guards refuse a return. It goes to main at once.

### 1. What leaves

| Files | Count | Note |
|---|---|---|
| The structures in `e2e5/xyz` and `e2e9/xyz` | 23 | No test may still read one |
| v0.10.0's geometry files | 78 | Its summaries and tables stay. The Cu and other files that hold none of these structures stay |
| What slice 06 kept for a later slice | its list | Each must have been replaced by 07, 08 or 09 |
| Atom rows in three text files | 3 | The file stays, the rows go, and one line says what was removed, when and why: `release-0.9.0/…/proof/excluded-samples.xyz.txt`, `release-0.10.4/slices/16-ci-green/SPEC.md`, `release-0.10.6/slices/09-graft-rmsd-tolerance/SPEC.md` |

**The list is `<planning>/si-closed-articles/FILES.csv`.** At the end, each of its paths is gone, has new contents (the 17 plans, three test plans and the inputs that keep their path), or has lost its rows. The proof accounts for all 238, plus Paton's four. If a v0.10.0 file is needed as an old-format example, slice 06 has made a synthetic one.

### 2. `tests/withdrawn.sha256` (R34, F17)

- Every removed file **whose path isn't used again**, from this slice and from slices 06 to 09, grouped by DOI. The list holds 39 entries at 5f19087 (6 Paton, 33 from slice 02); the new ones are added below them.
- **Not listed:** the 17 plans, the three case-study test plans, and every file that got new contents at the same path. The scrub refuses a listed path with any content, so it would refuse ours.
- **Why only now:** 22 of slice 06's files have the same bytes as v0.10.0 files that stay until this slice. The sha256s come from the commit before each removal.
- Before committing the list, check that no file that stays has a listed content.
- `WITHDRAWN` in `test_publish_scrub.py` gets the groups.

### 3. The private guard (R35, F11, F18)

- Turn on Liu's and Cheong's fingerprints for the whole tree: slice 03 built the switch as `--whole-tree`, and from this slice every run uses it. All four papers now run on every file. The fingerprint counts are slice 03's (its QA proof): Liu 2013 179 files, 132 ids, 71,697 atom rows; Cheong 2004 59, 56, 56,623; Paton 2011 4, 4, 220; CPA 36, 31, 136,937.
- Candidates are matched **by path**. A blob id is used only where nothing that stays has that id.
- **Test it before it counts:** at this commit it finds nothing. At the Start commit, on main and at all 17 tags it finds only withdrawn files. A planted file of each paper is found.
- Hand it to the lead for the pre-push script.

### 4. The end check (R36)

On this commit's whole tree, for all four papers: atom rows, ids, and distances against the papers' 23 files. **Zero hits, with the fingerprint counts fixed in slice 03.** Distances are measured on every structure file in the tree.

### 5. The list for the history rewrite (Appendix D, F18)

Private, in `<planning>/v0.10.7-rewrite/`. One line per entry: path, paper, blob ids of every version, and **how it must be matched**:

| Entry | Matched |
|---|---|
| Geometry files of the four papers | By content |
| Candidates: those of v0.3.0 to v0.10.0 (slice 01 removed 1,013 at 760d1e8; the draft PRD counted 1,010), and CPA's 109 (slice 01's 80 in `v0.10.4/` and 29 in `v0.10.1/`) | **By path.** Many have twins that must stay. Build the list from slice 01's removal, by name; a count that differs from it goes to the lead |
| The five `v0.3.0/` candidates older than the starting point | Not on the list, with the reason |
| Screenshots | By path |

This slice only writes the list. It runs no rewrite.

## Covers

US1, US3, US6

## 1. The Confidence Mandate

**Score: 9/10.** The removal is by a fixed list, and the guard has run on this tree and all tags for CPA. What could surprise is a test that still reads one of the files: slices 07 to 09 each end with the suite green while their old files are hidden.

## Mini-requirements

1. `FILES.csv` is accounted for, line by line.
2. The end check finds nothing, with the expected counts.
3. The scrub refuses a removed file at its path and under a new name, for each paper. It accepts the 17 plans.
4. `COUNTS` in `test_dump_stability.py` moves, each change explained. No other pin does.
5. Summaries, tables and every `ACCEPTANCE_RESULT.json` before v0.10.7 are byte-identical.

## 3. Implementation Plan (Task List)

- [ ] `hyper_codegraph.py index`; progress `executing`; Start sha. The sha256s for the list, before anything is removed.
- [ ] Removals by list; the three text files; `withdrawn.sha256`; the scrub's test; the counts.
- [ ] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [ ] The guard's tests and the end check on the commit. The rewrite's list.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** loosen a scan's limit, or drop a fingerprint to pass.
- **DO NOT** print a coordinate. The three text files hold them: edit by line number, and check with `--stat`.
- **DO NOT** list a file whose path is in use.
- **DO NOT** commit the private guard, its lists or the rewrite's list.
- **DO NOT** change `src/`, an `ACCEPTANCE_RESULT.json` or any other line of an older mission.
- **DO NOT** touch the Ru, NHC, Ir, S_N2 or openconf Cu structures.
- **DO NOT** rewrite history, move a tag, run `git gc` or push.

## Proof contract

- [ ] The account of `FILES.csv`: gone, new contents, rows removed; the counts add up.
- [ ] The end check: command, exit, fingerprint counts, files scanned, 0 hits.
- [ ] The guard at Start, main and the 17 tags: counts by rule. The planted files.
- [ ] The scrub's refusals, one per paper, in a throwaway worktree.
- [ ] `git diff --name-status <Start>..HEAD`, summarised.
- [ ] Both suites against slice 09. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

**The final gate is the lead's:** GitHub green on the branch, then main.

## Source material

- `missions/release-0.10.6/slices/10-paton-structures-out/SPEC.md`; slice 02's SPEC, section 5; the rewrite plan, sections 1 and 5.

## Intent visual

N/A. Files leave.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 09 (OPR.0.10.7.9), audited.
