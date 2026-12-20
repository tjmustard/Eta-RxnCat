---
id: OPR.0.10.7.2
slice: 02-cpa-external-si
mission: release-0.10.7
status: active
stage: wip
verified: "2026-12-20 against scaffold (hyper_scope slice create)"
created: "2026-12-20"
intent: "No file in git holds a CPA geometry or anything that can rebuild one: the case reads its four structures from the user's copy of the paper's SI, the CPA tests that need one skip without it and say why, and the scrub and a private guard refuse the files' return."
depends_on: [OPR.0.10.7.1]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executing
node_id: eta_rxncat_species_runner
parent: null
hacf_touches: ["tests/e2e/data/cases/cpa-aza-cope-falcone2021/**", "tests/fixtures/v0.10.1/**", "tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/**", tests/e2e/build_case_graph.py, tests/si_data.py, tests/withdrawn.sha256, tools/publish_scrub.py, "tests/unit/**/*.py", "tests/e2e/*.py", docs/tutorials/cpa-aza-cope.md, docs/case-studies/POLICY.md, docs/licence-inventory.md, README.md, CHANGELOG.md]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: the CPA structures leave the repository (external SI)

`depends_on`: slice 01 (OPR.0.10.7.1), audited. Node: `eta_rxncat_species_runner` (the case files and the plan pins). The tests touch `eta_rxncat_casestudy`, and the docs and the scrub's list touch `eta_rxncat_scaffold`. No `src/` change. CPU only, no engine run.

## Intent

No file in git holds a CPA geometry any more, or anything that can rebuild one. The numbers, the records and the tutorial stay. A user takes the four structures from the paper's SI, runs one command, and has the case as it is today. Without them, the CPA tests that need a structure skip and say why.

The paper: Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI `10.1039/d0ob02458a`. The article says CC BY 3.0. Its supporting information states no licence.

**TJ, 2026-12-14:** "B: Move out of git (rule)".

**The pattern exists.** ADR-0099 and v0.10.4's slice 13 did this for NHC, and v0.10.6's slice 07 for Ir. The resolver (`casestudy/si.py`), the skip helper (`tests/si_data.py`), the graph builder (`tests/e2e/build_case_graph.py`) and the scrub's two lists work as they are. CPA follows **NHC**: the user transcribes four xyz files by POLICY.md's procedure, because no committed script reads this PDF.

**Inputs,** in `<planning>/v0.10.7-precompile/`. Check each sha256 against the folder's `SHA256SUMS_resolve` first; a mismatch is a stop. They hold no coordinates.

| File | What it is |
|---|---|
| `proto_cpa.py` | Copies the 36 files out, derives the skeleton, builds and pins the graph. It ran on a private clone |
| `check_cpa.py` | The three plan digests and `case check`, with the files outside |
| `patch_toy.py` | The change to `toy_case` (section 4) |
| `twin_check.py` | Runs the stand-in of section 4 against deliberate breaks |
| `structure_guard.py`, `make_paths.py` | The private guard (section 5) |

### 1. Where each file goes

Outside means under `$ETA_RXNCAT_SI_DIR/cpa-aza-cope-falcone2021/`. On this machine the variable is `<home>/.local/share/eta-rxncat/si`, which holds NHC and Ir already.

| File in git today | Count | Outside | In git afterwards |
|---|---|---|---|
| `tests/e2e/data/cases/cpa-aza-cope-falcone2021/xyz/`: `A-1`, `TS-1-major`, `TS-1-minor`, `B-1` | 4 | The same paths. `si.sha256` pins them with the sha256s `case.yaml` already has | – |
| `graph/cpa.graph.yaml` | 1 | The same path, built anew | `graph/cpa.graph.skeleton.yaml` and `si.sha256` |
| `tests/fixtures/v0.10.1/review/`: `index.html`, `run_data.json` | 2 | `local-fixtures/v0.10.1/review/` | The bundle's other six files |
| `tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/review/`: the same two | 2 | `local-fixtures/v0.10.4/…` | The bundle's other files |
| `…uma-ens/ts_review/`: 14 `.xyz` and 14 `.mode.json` | 28 | `local-fixtures/v0.10.4/…` | `ts_review.json` |
| **Total** | **37** | | |

- **Copy before you delete.** Put the files in place, check each sha256 there, and only then `git rm`.
- The two bundles' `MANIFEST.sha256` files aren't edited. They go on listing two files that are absent, as NHC's does, and `SOURCES.md` says so.
- Of the 32 calculated files, tests read only the two `run_data.json`: `test_dump_stability.py` loads every file of that name and counts them. 27 others remain, Ru's of the same release among them, so the old format stays tested. The files are kept outside because the guard takes its fingerprints from them.
- `case.yaml`, the three plans, the summaries, `scheduler_run.json`, `ts_review.json`, the acceptance records and `PM.json` stay. They hold no geometry (the architect's scan of every tracked text file; the guard's atom-row scan finds none either).

### 2. The skeleton and the graph

The skeleton is the graph with each `coordinates` value replaced by `si_source: {file, order}`. **Measured on the clone:**
- every template is an exact permutation of its SI file: the SI's order for the two transition states, another order for the two minima;
- no number in the skeleton has three or more decimals;
- the rebuilt graph equals the old one as data.

Its head comment is new, so the file's sha256 changes from `fe8754d3…` to `03d99fd84c942ea3a1241d63141332b680ec743a50d2a0d422852220bb6ca76b`. Pin the one you get.

**What must not move:** the three plan digests, `51a7f95801142018` (gfn2), `71572a881a03935a` (uma) and `0b1693ce6aced967` (uma.ens), and their stage keys. On the clone all three held, and `case check` found nothing.

### 3. The texts

| Where | Change |
|---|---|
| `SOURCES.md`, "Source and licence" | Four structures and the graph aren't in the repository. What is there instead, the pins, the two bundles' manifests. The licence facts stay as they are. New: TJ decided on 2026-12-14, by his rule for third-party data, to keep the structures out |
| `SOURCES.md`, "Ensemble run" | "including the `ts_review/` structures" goes. The structures left on 2026-12-14; the numbers stay |
| `SOURCES.md`, new: "The four files" | The exact layout, below |
| `case.yaml`, `licence.committed` | The four `xyz/` lines go. "the cited printed energies and values in case.yaml" stays |
| `docs/tutorials/cpa-aza-cope.md` | A new section "Obtaining the SI", like NHC's, before "Before you start": DOI, the four files and their layout, `sha256sum -c`, `build_case_graph.py`, the variable, and what happens without it |
| `docs/licence-inventory.md`, the CPA row | "**No coordinates.**" and the cited values, in the form of the NHC row |
| `docs/case-studies/POLICY.md`, "Third-party data" | CPA joins the list of external-SI cases (v0.10.7), and the sentence on "v0.10.2 to v0.10.6" still reads true |
| `README.md` | The reference's "Used for", and the v0.10.1 case: the structures are supplied by the user |
| `CHANGELOG.md`, `[Unreleased]` | What left, when, why, and that the old tags still hold the files **as of this date** |
| Docstrings | `tests/si_data.py`, `test_cpa_case.py`, `test_min_rmsds_chunked.py` ("committed case geometries") |

**The layout a user must match.** Without it nobody can reach the pinned sha256s, and it isn't written down anywhere today.
- Line 1 is `123`. Line 2 is the title. Then 123 rows: the symbol and three numbers with six decimals, one space between them. The file ends with a newline.
- The four titles. Their numbers are the printed energies that `case.yaml` already cites:

```text
A-1 - Falcone & Grayson OBC 2021 SI p.S206-S208 - M06-2X/6-31G* E = -8271.56668124 G = -8270.684820 Hartree
TS-1-major - Falcone & Grayson OBC 2021 SI p.S74-S76 - M06-2X/6-31G* E = -8271.53713845 G = -8270.650848 Hartree
TS-1-minor - Falcone & Grayson OBC 2021 SI p.S138-S141 - M06-2X/6-31G* E = -8271.53796019 G = -8270.651163 Hartree
B-1 - Falcone & Grayson OBC 2021 SI p.S335-S337 - M06-2X/6-31G* E = -8271.58987569 G = -8270.703401 Hartree
```

Don't write that the licence question is settled, that the files are unlicensed for certain, or that a rule was broken.

### 4. Tests

`requires_cpa` goes in `tests/si_data.py`, beside `requires_nhc` and `requires_ir`. Tests that go through `named()` or `si_mark` skip by themselves once `si.sha256` is there.

**Three ways to treat a test, in this order of preference:**

| | When | Tests |
|---|---|---|
| **Keeps running everywhere** | It needs no coordinate. Validate the YAML with `CaseSpec` instead of `load_case`, or read the skeleton's symbols | In `test_cpa_case.py`: the transcription hashes, the confirmed values, the index lists, the gate windows, and every test on `derive_case_pm`. In `test_tutorial_runner.py`: the cited papers; the misspelt command |
| **Runs on something invented** | It only borrows CPA as a large molecule or as a tutorial | Below |
| **Skips without the SI** | It tests CPA itself | The rest, listed in the proof |

**Invented stand-ins. They replace the twins of the Draft PRD** (its R7), which wanted Ru or S_N2:

| Module | Stand-in |
|---|---|
| `test_tutorial_runner.py` (`toy_case`) and `test_acceptance_record_case.py`, which builds on it | `toy_case` writes four files with CPA's elements at invented points and puts their sha256s in its copy of the manifest. The toy plan never reads them. **The Draft PRD missed the second module:** it would have skipped almost whole |
| `test_min_rmsds_chunked.py` | A bond graph, F-(CH2)16-(C)73-Cl, with points from a seeded generator: 123 atoms and 65,536 automorphisms, CPA's two numbers. The code under test reads only arrays |
| `test_dedup_fallback.py` (1), `test_identity_check.py` (1) | The same graph; and a small invented bond list. Both functions read elements and bonds, no coordinate |

- For `test_min_rmsds_chunked.py`, `test_dedup_fallback.py` and `test_identity_check.py` the CPA version stays too, with the skip.
- **A stand-in counts only if it fails where the CPA version fails** when the code is broken on purpose. Results: section 6.
- Ru alone isn't enough: a graph with a metal uses heavy atoms only, and Ru's has 32 automorphisms.

**`test_shipped_plan_keys_v0106.py`.** It runs without the SI, so the three CPA plans join `NOT_BOUND`. Their rows move, **with the same digests**, to a test of their own under `requires_cpa`, as the Ir plan's did. `test_no_plan_left_unbound_declares_breaking_bonds` then leaves them out like the Ir plan, because `uma.ens.plan.yaml` declares breaking bonds.

**`test_research_initial_mode.py`.** The CPA row skips. Add one check of the YAML alone, which needs no structure: `uma.ens.plan.yaml` is the only plan file that sets `research_initial_mode`.

**The pins that move: three.** Any other is a stop.

| Pin | Change |
|---|---|
| `CASE_DUMP_SHA256`, CPA's row | `case.yaml`'s licence text changes |
| `COUNTS["run_data.json"]` in `test_dump_stability.py` | 29 → 27, the two bundles, with one sentence in its docstring. The other three counts stay |
| `WITHDRAWN` in `test_publish_scrub.py` | A second group, for DOI `10.1039/d0ob02458a`. (Read from v0.10.6's slice 10 before its commit. If it ended up different, follow what is on main) |

**The three CPA plan pins in `test_dump_stability.py` don't move, but they skip without the SI,** because loading a plan reads its graph. The Draft PRD's Appendix C said they wouldn't.

**Skips.**
- **Without the SI:** the suite exits 0. The proof lists every new skip by test id. Each is a CPA test with the shared reason, and each passes here with the SI. **This is the release's one exception to "a new skip is a failure".** Any other new skip is a stop.
- **With it:** the number of CPA, NHC and Ir skips is **0**. A missing file only skips, so exit 0 alone would hide a broken folder.

### 5. The guards

**In the repository.**
- `si.sha256` guards the four xyz files and the graph. The scrub refuses the paths, and the contents under any name.
- `tests/withdrawn.sha256` gets the 32 calculated files, under a comment that names the DOI and the date.
- No file that stays has one of these contents: measured by blob id at `2d4e405`, on main and in all 17 tags.

**Outside the repository: the private pre-push guard.** The scrub reads its lists from each commit's own files, so it can't stop an old branch, which has no list. `structure_guard.py` can. It holds no coordinate and stays outside git, and the lead runs it.

| Rule | What it refuses |
|---|---|
| `path` | The candidates that slice 01 removed, by path: 1,119 paths. **Never by id,** because many are identical to files that stay. Five files in `v0.3.0/` aren't on the list: the history rewrite keeps them in the old tags |
| `id` | The 36 withdrawn CPA files, by blob id, under any name |
| `atoms` | Three or more CPA atom rows in any tracked text file. Also in a saved log, so a red GitHub run can be scanned |

**Tested on the repository as it is** (names and counts only): at `2d4e405`, on main and in all 17 tags it finds exactly the withdrawn files and no file that stays. With the 37 files gone, `id` and `atoms` find nothing. It recognises a known file. An empty or unexpected fingerprint set exits 2.

**For the builder:** point it at the real SI folder and run it on your commit (`tree`) and on the range since Start (`range`). Both must be clean. `range` looks at what each commit adds and at the tip's whole tree, because a file that comes back may not show up as a new object.

**For the lead:** add it to the pre-push script. Slice 03 adds Liu, Cheong and Paton.

### 6. What was measured

All on throwaway clones at `2d4e405`, through the host line, by the resolve seat (12-15 and 12-20). The prototype of this slice (`proto_cpa.py`) was applied to the clones; the builder's own run is the full check.

| Check | Result |
|---|---|
| **The suite with the 37 files gone and no SI folder** (`suite_nosi.sh`) | 48 failed, 44 errors, 5,825 passed, 97 skipped (18 min, exit 1). **Every failure is in a module that section 4 covers:** `test_acceptance_record_case` 44 errors, `test_cpa_case` 19, `test_min_rmsds_chunked` 18, `test_tutorial_runner` 4, `test_node_energy_compare` 2, and one each in `test_plan_bonds`, `test_dedup_fallback`, `test_identity_check`, `test_shipped_plan_keys_v0106` and `test_dump_stability` (the 29 → 27 count). No other module fails |
| **The invented `toy_case`** (`patch_toy.py`, then `test_tutorial_runner` and `test_acceptance_record_case`) | 77 passed, 2 failed (exit 1). The two read the committed case, not the toy: `test_the_real_case_check_block_passes_offline` skips under `requires_cpa`; `test_the_tutorial_cites_every_paper` reads the DOIs with `CaseSpec` (section 4, first row). **The toy must also render its graph:** write the invented files in each file's row order (the inverse of `si_source.order`), then `build_case_graph.render` into `graph/cpa.graph.yaml`. Without it the compare block fails; with the rows in graph order, `render` refuses ("symbols differ") |
| **The stand-in against CPA** (`twin_check.py`, four breaks of `_rmsd.py`) | Intact, both pass. "No layout fix": both fail 2 of 14 chunk shapes. "Last chunk only": both fail the default-budget case and 10 of 14 shapes. "Budget ignored": both fail the working-set test. **"No span join": CPA fails the trailing-chunk test at seed 0, the stand-in doesn't.** At seeds 1, 2, 4, 5 and 6 the stand-in fails it with the break and passes intact (`seed_search.py`). **The stand-in's trailing-chunk case uses seed 1, with a comment that says why.** The builder repeats this mutation |
| Skeleton, graph, plan digests, case check (`check_cpa.py`) | Skeleton in SI order; the graph rebuilt from the skeleton is equal as data; the three plan digests hold; `case check` 0 findings |
| Private guard (`structure_guard.py`) | At `2d4e405`, on main and at 17 tags: exactly the withdrawn files |

## Covers

US1, US3, US4, US6

## 1. The Confidence Mandate

**Score: 9/10.** Every failure without the CPA files falls in a module that section 4 treats, and nothing else breaks. The two stand-ins were run against CPA on four deliberate breaks; the one gap found (the trailing-chunk seed) has its fix, measured.

**Not measured:** the whole slice applied at once. The pieces were run apart, on clones. The builder's suites, with and without the SI, are the check.

## Mini-requirements

1. `git ls-files` lists none of the 37 files, and `structure_guard.py` finds no `id` or `atoms` hit on the commit.
2. With the four xyz files in place, `build_case_graph.py` gives a graph, `case check` exits 0, and the three plan digests are unchanged.
3. Both suite states are as under "Skips". The proof's list of new skips holds only CPA tests.
4. Each stand-in fails where its CPA version fails, on the same deliberate breaks.
5. Three pins move, and no other.
6. Every text in section 3 is true. The tutorial gives a user all that the pins need, the layout and the titles included.
7. The scrub refuses each of the 37 files at its old path and under a new name.

## 3. Implementation Plan (Task List)

- [x] `hyper_codegraph.py index`; progress `executing`; record the Start sha; check the inputs' sha256s.
- [x] Copy the 36 files outside (all but the old graph) and check them there. Skeleton, graph, `si.sha256`; `case check` and the three digests.
- [x] `git rm` the 37 files. `tests/withdrawn.sha256`.
- [x] `tests/si_data.py`, the tests of section 4, the three pins.
- [x] The breaks of section 4, through the host line.
- [x] The texts. Sweep the repository for links to the removed files.
- [x] Stage the new files, then both suites through the host line at 4096 MiB (SR-2). The gates below.
- [x] Commit named files; then the private guard on the commit and on the range.
- [x] Updater once; proof; scrub again; progress `executed`; hand back. **Don't push.**

**For the audit.**
- Make the four files yourself from the paper's SI by the tutorial's steps, if TJ's copy of the SI is at hand. It's the one way to show that the steps are enough. Otherwise say that it wasn't tried.
- Map `tests/withdrawn.sha256` to `eta_rxncat_scaffold` if slice 10 of v0.10.6 hasn't.

## 4. The Negative Space (Constraints)

- **DO NOT** commit, print or log a coordinate or a displacement, SI text or an SI file name. `git show` and `git diff` of the removal print them: use `--stat` or `--name-status`.
- **DO NOT** print from `graph/cpa.graph.yaml` at all. Its rows get past a simple filter.
- **DO NOT** open `tests/candidate_outputs/`.
- **DO NOT** take a stand-in's points, distances or angles from a CPA file. Elements, counts and bond lists are fine.
- **DO NOT** skip, xfail or deselect a test except as section 4 says.
- **DO NOT** change a check value, a window, a measured number, a plan, `casestudy/si.py`, `build_case_graph.py`, `tools/publish_scrub.py` or `src/`.
- **DO NOT** edit a bundle's `MANIFEST.sha256`, an `ACCEPTANCE_RESULT.json`, an ADR or an older mission.
- **DO NOT** touch the Ru, NHC, Ir, S_N2, Liu or Cheong files.
- **DO NOT** commit the private guard or its path list.
- **DO NOT** rewrite history, move a tag, run `git gc` or expire a reflog. **DO NOT** push.

## Proof contract

- [ ] The inputs' sha256s. The 36 files' sha256s outside, taken before the removal. No coordinate.
- [ ] The graph's sha256, the three plan digests, and `case check`'s exit.
- [ ] `git diff --name-status <Start>..HEAD`: 37 deletions and the named edits. Nothing under `src/`.
- [ ] **The no-extras suite as GitHub runs it** (`uv sync --frozen` into a scratch environment, `ETA_RXNCAT_SI_DIR` unset): command, exit, totals, and every new skip by test id.
- [ ] **The main environment's suite,** with `ETA_RXNCAT_SI_DIR` set: command, exit, totals, and 0 CPA, NHC and Ir skips.
- [ ] The breaks: for each stand-in, which break, and that both versions fail.
- [ ] What GitHub no longer checks, by name, in one list.
- [ ] The three pins, old and new, and the sentence that no other moved.
- [ ] The scrub, in a throwaway worktree: one file back at its path, then under another name. Exit 1 each time, with the category.
- [ ] The private guard on the commit and on the range: exit, counts, and its fingerprint line.
- [ ] ruff, the ruff format oracle, mypy, `hyper_lore.py validate` and the scrub, each with command and exit.

**The final gate is the lead's:** GitHub green on the branch, then main.

## Source material

- ADR-0099, ADR-0090. `docs/case-studies/POLICY.md`, "Transcription" and "Third-party data".
- NHC's case directory, tutorial and tests as the model; `missions/release-0.10.6/slices/07-ir-external-si/SPEC.md`.

## Intent visual

N/A. The files move and no structure changes.

## Slice rules

SR-1 to SR-8 as in the mission SPEC §5 "Slice rules", verbatim.

## Status

- compiled

## Dependencies

- Slice 01 (OPR.0.10.7.1), audited. The private guard's path list assumes its removal.
