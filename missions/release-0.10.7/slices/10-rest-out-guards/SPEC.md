---
id: OPR.0.10.7.10
slice: 10-rest-out-guards
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-30 against c49451a (replan: six unit data files, T-26)"
created: "2026-12-21"
intent: "The current version holds no structure from Liu 2013, Cheong 2004, Paton 2011 or Falcone 2021 and nothing calculated from one, a whole-tree scan shows it, and the scrub and the private guard refuse a return."
depends_on: [OPR.0.10.7.9]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: ["tests/e2e/data/e2e5/xyz/**", "tests/e2e/data/e2e9/xyz/**", "tests/fixtures/**", tests/withdrawn.sha256, tests/unit/test_publish_scrub.py, tests/unit/test_dump_stability.py, "tests/unit/**/*.py", tests/unit/casestudy/data/formulas/plans/gfn2.plan.json, tests/unit/casestudy/data/formulas/plans/uma.plan.json, tests/unit/casestudy/data/minimal/plans/gfn2.plan.json, tests/unit/casestudy/data/README.md, tests/unit/orchestrator/data/v070_member1_start.xyz, tests/unit/orchestrator/data/v070_sample6_start.xyz, tests/unit/review/data/v090_toy_run_data.json, "tests/data/old_format/**", missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/excluded-samples.xyz.txt, missions/release-0.10.4/slices/16-ci-green/SPEC.md, missions/release-0.10.6/slices/09-graft-rmsd-tolerance/SPEC.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the rest leaves, the guards are complete, and the end check runs

`depends_on`: slice 09 (OPR.0.10.7.9), audited. Node: `eta_rxncat_scaffold` (the scrub's list); the fixtures map to `eta_rxncat_species_runner`. No `src/` change. CPU only.

## Intent

After this slice the current version holds no structure from Liu 2013, Cheong 2004, Paton 2011 or Falcone 2021, and nothing calculated from one. A scan of the whole tree shows it, and two guards refuse a return. It goes to main at once.

**Replanned 2026-12-30** (mission T-26): six unit data files with Liu 2013 geometry that no slice touched join this slice (§1a).

### 1. What leaves

| Files | Count | Note |
|---|---|---|
| The structures in `e2e5/xyz` and `e2e9/xyz` | 23 | No test may still read one |
| v0.10.0's geometry files | 78 | Its summaries and tables stay. The Cu and other files that hold none of these structures stay |
| What slice 06 kept for a later slice | its list | Each must have been replaced by 07, 08 or 09 |
| Atom rows in three text files | 3 | The file stays, the rows go, and one line says what was removed, when and why: `release-0.9.0/…/proof/excluded-samples.xyz.txt`, `release-0.10.4/slices/16-ci-green/SPEC.md`, `release-0.10.6/slices/09-graft-rmsd-tolerance/SPEC.md` |
| Unit data files (§1a) | 6 | Three case-study plans get our contents at their path; two v0.7.0 starts and the v0.9.0 toy run leave |

**The list is `<planning>/si-closed-articles/FILES.csv`.** At the end, each of its paths is gone, has new contents (the 17 plans, three test plans and the inputs that keep their path), or has lost its rows. The proof accounts for all 238, plus Paton's four. If a v0.10.0 file is needed as an old-format example, slice 06 has made a synthetic one.

### 1a. The six unit data files (T-26)

**How they were found** (resolve, 2026-12-30, at `c49451a`). The private guard of slice 03 (`own_structures_guard.py`, sha256 `7405cc5e…`) was run as `tree --whole-tree HEAD` through a wrapper that lists every hit path, not only unexpected ones, and a second time with the path rule off, so that only content is judged. It prints paths and counts, no coordinate. The fingerprint counts were slice 03's. Results:
- **By path:** 130 hits (Liu 82, Cheong 48), plus distance hits on the 23 files in `e2e5/xyz` and `e2e9/xyz`.
- **By content:** 113 id hits (Liu 68, Cheong 45), 0 atom-row hits, and the same 23 distance hits. Every id hit is at a `FILES.csv` path. The other 17 path hits already have new contents: the 14 Tier 1 to 4 plans and the 3 `tests/data/crest` inputs.
- **Not covered:** compared with the `hacf_touches` of slices 08, 09 and 10, six tracked files are left. All six are id hits, Liu 2013, `FILES.csv` lines 237 to 242. Slice 08's auditor found four of them, and the lead's note about slice 07's audit found a fifth. The sixth is `v070_sample6_start.xyz`. No other file is left.

| File | Read by | What happens |
|---|---|---|
| `tests/unit/casestudy/data/formulas/plans/gfn2.plan.json`, `…/minimal/plans/gfn2.plan.json` (same bytes) | `casestudy_helpers.py` (`fake_run`, `write_summaries`), the `test_casestudy_*` modules, `test_metal_contracts`, `test_node_energy_compare`, `test_plan_bonds`, `test_si_resolver`, `tests/unit/cli/test_case_cli.py` | **New contents, same path.** A copy of our promoted plan `tests/fixtures/v0.10.7/t4.gfn2/runs/pruned/plan.json`, written in the original's layout (indent 1, newline at the end). Both files stay byte-equal |
| `tests/unit/casestudy/data/formulas/plans/uma.plan.json` | the same | **New contents, same path.** Our `tests/fixtures/v0.10.7/t4.uma/runs/pruned/plan.json`, with the same addition the original made to its source: a `gfn2_x` level (our GFN2 plan's level under that id) and `refine_levels: [{kind: single_point, level_id: gfn2_x}]`. No other field changes |
| `tests/unit/orchestrator/data/v070_member1_start.xyz`, `v070_sample6_start.xyz` | `tests/unit/orchestrator/test_ts_fallback_seed_checks.py` | **Removed.** The member start becomes our TS1a_n start, `tests/fixtures/v0.10.7/structures/TS1a_n.start1.relaxed_start.xyz`. The topology is its perceived bonds plus the forming bonds (1, 2) and (3, 5), which are TS1a_n's in our plans. Sample 6 is built in the test from that start: one hydrogen placed 0.438 Å from a diene carbon, so `find_clash` reports it. The docstring says it is a made clash |
| `tests/unit/review/data/v090_toy_run_data.json` | `tests/unit/review/test_case_section.py` (`COMMITTED`; the v0.9 example of `test_the_committed_examples_cover_the_three_versions`) | **Removed.** It is replaced by a synthetic v0.9.0 `run_data.json` that `tests/data/old_format/make_synthetic.py` makes, as slice 06 did (F6). It goes under `tests/data/old_format/v0.9.0/`, with a `synthetic_` name, `invented` in its content and an invented four-atom toy. It is in the v0.9.0 layout, so it uses the removed file's key names, `provenance.eta_version` 0.9.x, and no field that came later. `COMMITTED` reads it in place of the old file |

- **What we know about the facts:** our plans match the originals on node ids, levels, forming bonds and atom counts. Only the atom order of `downstream_exo_minor` differs, and so does the alignment RMSD in the metadata. Our TS1a_n start has the old member's first 17 elements in the same order. The old file has 24 atoms, ending in an ethyl group; ours has 18. So `H_ATOM = 16` is still a hydrogen and `FAR_ATOM = 0` is still a carbon. Sample 6's old pair (4, 21) named an ethyl hydrogen, so the pair moves.
- **R30.** Expected values may move, each with its old value, new value and reason. Examples are atom and bond counts, the clash pair, the `make_synthetic.py` file list, and a value from `fake_run` that comes from the plan. If the construction keeps them, the distance 0.438 Å and the ratio 0.409 stay. `SEED_CLASH_FACTOR`, `abs=0.001` and every limit, window and tolerance never move. A promoted fixture is only copied, never re-taken; if one would need a re-take, that is a stop for TJ.
- **What the tests lose:** the sample-6 clash was made by eta's own sampler, and now it is built by hand. The v0.9.0 example becomes synthetic, as the v0.6.0 and v0.7.0 ones did in slice 06. The proof names both losses.
- **Refusal.** The three removed paths aren't used again. They go into `withdrawn.sha256` under Liu's DOI (§2), with the sha256 from the commit before the removal. The three plans are not listed (F17). `REMOVED` in `tests/e2e/removed_originals.py` lists fixture originals that have a numbers file; these three have none, so the withdrawn list is what refuses them.
- `tests/unit/casestudy/data/README.md`: the sentence about where the plans come from names our v0.10.7 plans.

### 2. `tests/withdrawn.sha256` (R34, F17)

- Every removed file **whose path isn't used again**, from this slice and from slices 06 to 09, grouped by DOI. The list holds 39 entries at 5f19087 (6 Paton, 33 from slice 02); the new ones are added below them.
- §1a's three removed unit data files go under Liu's DOI.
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

**Score: 9/10.** The removal is by a fixed list, and the guard has run on this tree and all tags for CPA. What could surprise is a test that still reads one of the files: slices 07 to 09 each end with the suite green while their old files are hidden. The six files of §1a were found by the whole-tree scan before this slice, and their readers by name. Each route copies a promoted file or follows slice 06's synthetic files.

## Mini-requirements

1. `FILES.csv` is accounted for, line by line.
2. The end check finds nothing, with the expected counts.
3. The scrub refuses a removed file at its path and under a new name, for each paper. It accepts the 17 plans.
4. `COUNTS` in `test_dump_stability.py` moves, each change explained. No other pin does.
5. Summaries, tables and every `ACCEPTANCE_RESULT.json` before v0.10.7 are byte-identical.
6. The six unit data files of §1a are handled as its table says. Their readers pass. Each moved expected value is on the R30 list, and no limit, window or tolerance moved. The content-only scan finds no hit at the three plan paths.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha. The sha256s for the list, before anything is removed.
- [x] Removals by list; the three text files; `withdrawn.sha256`; the scrub's test; the counts.
- [x] §1a: the three plans copied from our promoted plans; the synthetic v0.9.0 file and its script; the two starts and the toy run removed; their readers switched; the R30 list.
- [x] Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit named files.
- [x] The guard's tests and the end check on the commit. The rewrite's list.
- [x] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

## 4. The Negative Space (Constraints)

- **DO NOT** loosen a scan's limit, or drop a fingerprint to pass.
- **DO NOT** print a coordinate. The three text files hold them: edit by line number, and check with `--stat`.
- **DO NOT** list a file whose path is in use.
- **DO NOT** commit the private guard, its lists or the rewrite's list.
- **DO NOT** change `src/`, an `ACCEPTANCE_RESULT.json` or any other line of an older mission.
- **DO NOT** touch the Ru, NHC, Ir, S_N2 or openconf Cu structures.
- **DO NOT** rewrite history, move a tag, run `git gc` or push.

## Proof contract

- [x] The account of `FILES.csv`: gone, new contents, rows removed; the counts add up.
- [x] The end check: command, exit, fingerprint counts, files scanned, 0 hits.
- [x] The guard at Start, main and the 17 tags: counts by rule. The planted files.
- [x] The scrub's refusals, one per paper, in a throwaway worktree.
- [x] §1a: each of the six files with its route; the plans' sha256s against their sources; the synthetic file's name, script and sha256; the readers before and after; the R30 list; the two coverage losses.
- [x] `git diff --name-status <Start>..HEAD`, summarised.
- [x] Both suites against slice 09. ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

**The final gate is the lead's:** GitHub green on the branch, then main.

## Source material

- `missions/release-0.10.6/slices/10-paton-structures-out/SPEC.md`; slice 02's SPEC, section 5; the rewrite plan, sections 1 and 5.
- §1a: slice 06's SPEC (F6) and `tests/data/old_format/make_synthetic.py`; slice 08's SPEC §5; our promoted plans and structures under `tests/fixtures/v0.10.7/`.

## Intent visual

N/A. Files leave.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 09 (OPR.0.10.7.9), audited.
