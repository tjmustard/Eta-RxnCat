---
id: OPR.0.10.7.3
slice: 03-recipe-starts
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-21 against scaffold (hyper_scope slice create)"
created: "2026-12-21"
intent: "eta gets its own start structures for 12 transition states and 11 molecules, made by a committed script from a SMILES and a table of round numbers before any search runs, and private scans show that no paper geometry is in them."
depends_on: [OPR.0.10.7.2]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/structures/**", tests/unit/test_own_structures.py]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the recipe, the 35 starts and the private scans

`depends_on`: slice 02 (OPR.0.10.7.2), audited. Node: `eta_rxncat_species_runner` (the new test data and its test). No `src/` change. CPU only: RDKit, no GFN2, no UMA, no search.

## Intent

eta gets its own start structures for 12 transition states and 11 molecules, made by a script from a SMILES and a table of round numbers. They're committed before any search runs, so anyone can see that the order was: recipe, start, search, result. The private scans that prove the papers' geometries aren't in them are built here too.

**Nothing that exists is replaced in this slice.** The old 23 files stay until slice 10, and no test switches yet.

**Inputs,** in `<planning>/v0.10.7-precompile/`. Check each sha256 first; a mismatch is a stop.

| File | sha256 | Use |
|---|---|---|
| `APPENDIX_B.md`, revision 2 | `fc846d631438808a780564f38122de722c9dde4a325f299ecc3c24c7410e8e34` | **The recipe.** Everything the script needs is in it |
| `evidence/appendix_b/table.json` | in `SHA256SUMS_resolve` | The same table as data. If it differs from the text, the text wins and the difference is a finding |
| `structure_guard.py` | in `SHA256SUMS_resolve` | The private guard from slice 02 |

### 1. What is committed

All under `tests/e2e/data/structures/`:

| File | What it holds |
|---|---|
| `RECIPE.md` | Appendix B, sections 1 to 6: sources, rules, tables, the graft, the molecules, the method. It names the two papers with their DOIs, and says what came from the 23 old files and who chose the orientations |
| `recipe.json` | The table as data, with the seed that passed for each start |
| `seeds.py` | Makes the starts from `recipe.json` with RDKit alone |
| `starts/*.xyz` | 35 files: two for each TS (`<name>.start1.xyz`, `<name>.start2.xyz`), one for each molecule (`<name>.start.xyz`). The comment line gives the name, the DOI and "start made by seeds.py", and no energy |
| `starts.sha256` | The 35 files, in `sha256sum` format |

And `tests/unit/test_own_structures.py` (section 3).

**The recipe is committed as it stands.** If a value is missing or looks wrong, stop and tell the lead. Don't choose one.

### 2. Building clean (R12, F12)

The committed starts are made in a folder that can't hold an old geometry:
1. Commit `RECIPE.md`, `recipe.json` (without seeds) and `seeds.py` first. That commit is the record that the recipe came before the starts.
2. `git archive` that commit into an empty folder, leaving out the 237 files. There's no `.git` in it. Check that none of the 237 paths is there.
3. Run `seeds.py` in that folder, with the network off and `ETA_RXNCAT_SI_DIR` unset. Record the files it opens (`strace -e trace=openat`, or Python's audit hook): its own script, its table, and the environment's packages. Any other file is a stop.
4. Run it a second time in a second empty folder. The bytes must be equal.
5. Copy the starts back, write the seeds into `recipe.json`, commit.

**The 237 files** are listed by path in `<planning>/si-closed-articles/FILES.csv` (242 rows). Leave out Paton's four, which are gone. What stays is the 237 and `missions/release-0.10.6/slices/09-graft-rmsd-tolerance/SPEC.md`. Resolve checked the counts per group against Appendix E of the Draft PRD, and they're equal. All 238 were present at `2d4e405`.

### 3. What is checked where (F21)

| Where | What |
|---|---|
| **On GitHub,** in `test_own_structures.py` | Rebuild the starts with the recorded seeds. Check distances, every rule of the table, bonds and stereochemistry on the rebuilt ones, and the same on the committed ones. Check the committed files against `starts.sha256` |
| **Here,** by the builder and again by the auditor | `seeds.py --check`: regenerated and committed coordinates agree within 0.001 Å. Record the command and the largest difference |

**The GitHub test never compares a regenerated coordinate with a committed one.** The red team found that another type of processor can give a start that looks different in its numbers and is the same structure. The two roundings in the recipe fixed that on every processor path we could try, but not all could be tried.

Two more tests, so that the checks can fail:
- **Wrong form:** each result rule of Appendix B refuses its counterpart. TS1a endo on exo and the reverse; the same for TS1b; N_14 and N_14_prime.
- **Wrong rule:** one changed sign or one swapped H in the table makes the start fail.

### 4. The private scans (R13, F11)

They extend `structure_guard.py`, outside git. The script prints names, counts and distances between structures, never a coordinate.

| Scan | Against | A hit |
|---|---|---|
| Atom rows | Liu's and Cheong's 23 files, and every geometry in the other 214 files; Paton's, from the private copy of the old history; CPA, as now | Three matching rows |
| Distances | **The 23 paper files only** | The largest difference between two sets of interatomic distances is under 0.002 Å, for the same elements, in the same atom order |

- **Don't scan distances against eta's old results.** Our saddles will be numerically the same as those, and TJ knows it (D1).
- **The fingerprint counts are fixed here:** files, ids and atom rows per paper. Record them in the proof and in the script. A run with any other count exits 2, "this run proves nothing".
- **Liu's and Cheong's fingerprints can't run on the whole tree yet,** because their files stay until slice 10. Until then they judge only files that the range **adds or changes**, and the 35 starts. A switch in the script turns them on for the whole tree, and slice 10 sets it. Paton and CPA run on the whole tree now.
- **The scan must be able to find something.** Show each of these, in a scratch folder: one of the 23 files under another name; the same file turned and moved, which only the distance scan can find; one old eta result; one Paton file. All four must be hits.
- **Test against what stays** (F18): at HEAD, on main and at all 17 tags, Paton's and CPA's rules hit only withdrawn files, and Liu's and Cheong's hit only paths in `FILES.csv` and the candidates. Any other hit goes to the lead before the guard counts.

Then scan the 35 starts and everything else this slice adds. No hit.

## Covers

US3, US5

## 1. The Confidence Mandate

**Score: 9/10.**

- The recipe was built twice from its text alone, by the architect and by the red team with a second builder of its own. All 35 starts build, with seed 8 or lower.
- With the two roundings, all 35 files were byte-identical on six processor paths on this machine (architect; the red team tried the same fix).
- The guard's `tree`, `range` and `text` modes ran on this repository for CPA in slice 02.

**Not measured:** the AVX-512 path, and the fingerprint counts for Liu, Cheong and Paton. Section 4 fixes them.

## Mini-requirements

1. The commit with the recipe and the script is older than the commit with the starts.
2. 35 starts meet every rule, and no old file was opened to make them.
3. The test passes without any SI folder, and fails on a wrong form and on a wrong rule.
4. `--check` passes for the builder and for the auditor, each on a fresh run.
5. Each scan finds its planted file, the counts are fixed, and nothing this slice adds is a hit.
6. No plan, pin, fixture or existing test changes. The suites differ from slice 02 only by the new tests.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; Start sha; the inputs' sha256s.
- [x] `RECIPE.md`, `recipe.json`, `seeds.py`. Commit (the recipe's commit).
- [x] The clean folder, two runs, the opened files. The starts, seeds and `starts.sha256`.
- [x] `test_own_structures.py`, with its two tests that must fail.
- [x] The scans, their planted files, the counts, the run on HEAD, main and the tags.
- [ ] Scan the new files **before** they're staged. Both suites through the host line at 4096 MiB (SR-2). The gates below. Commit.
- [ ] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

**For the audit:** build the starts yourself in a clean folder from the recipe's commit, run `--check`, and compare `RECIPE.md` with Appendix B, value by value. Map the new files to `eta_rxncat_species_runner`.

## 4. The Negative Space (Constraints)

- **DO NOT** open any of the 237 files, print from one, or measure anything on one, except inside the private scans. `git show` and `git diff` print them.
- **DO NOT** open the papers or their figures.
- **DO NOT** change a value of the recipe, add a start, or choose a seed for any reason but the recipe's rule: the first that passes.
- **DO NOT** align a start to another structure.
- **DO NOT** run GFN2, UMA or a search.
- **DO NOT** loosen a scan's limit.
- **DO NOT** commit the private scripts, `FILES.csv` or a fingerprint.
- **DO NOT** write that our structures differ from eta's old results, or call our `N_14` the paper's N-14.
- **DO NOT** change `src/`, a plan, a pin or an existing test.

## Proof contract

- [ ] The inputs' sha256s; both commits' shas, in order.
- [ ] The clean folder: how it was made, the check that none of the 237 paths is in it, and the list of opened files.
- [ ] The table of 35 starts: seed, forming distances, rules met, sha256. No coordinate.
- [ ] `--check`: command, exit, largest difference.
- [ ] The two tests that must fail, and how they failed.
- [ ] The fingerprint counts per paper, the four planted files, and the results at HEAD, main and the 17 tags (counts and path groups).
- [ ] The scan of every file this slice adds: no hit.
- [ ] Both suites (without any SI folder in a no-extras environment; with it in the main one): command, exit, totals against slice 02.
- [ ] ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

## Source material

- The plan TJ approved, `<planning>/v0.10.7-own-structures/OWN_STRUCTURES.md`, sections 1 and 3.
- `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/seeds.py`, the model for a committed seed script.
- Liu 2013, DOI `10.1021/ja408437u`; Cheong 2004, DOI `10.1021/ja0464746`.

## Intent visual

N/A. New data files and their test.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 02 (OPR.0.10.7.2), audited.
