---
slice: OPR.0.10.7.3
candidate_sha: df21858
artifact_type: guard
verdict: CLEAR
money_evidence: "35 starts from the committed recipe; 195 tests, 13 of 13 mutants caught; private scans 0 hits"
---

# Slice 03 builder evidence (not a QA verdict)

Start `529e666c12312fc7a80b0f0fcf76296030463dc2`. Code commit `df21858` (the last code change).
CPU and RDKit only: no GFN2, no UMA, no search. No file under `src/`, no plan, pin, fixture or
existing test changed. `<scratch>` is the builder's scratch directory under `<home>`; `<planning>`
is the mission's planning folder. No coordinate, distance or atom row read from an old file is
printed here.

## Commits, in order

1. `9e32f96` recipe commit: `RECIPE.md`, `recipe.json` (no seeds), `seeds.py`. Nothing else.
2. `afd7e0f` TJ's lore-approval commit (ADR-0112). It swept up my uncommitted work: the 35
   starts, `starts.sha256`, `recipe.json` with seeds, `test_own_structures.py`, the slice SPEC and
   PROGRESS files, and one ledger line. Not pushed.
3. `df21858` test: the rebuild test also checks the frame (see the mutation result for M8).
4. The proof commit (this file, ledger, lore marks, progress).

**Deviation 1 (for the auditor).** The starts entered a commit before the private scan, through the
lore-approval commit, not through mine. The recipe commit `9e32f96` still precedes them. The lead
ordered the scan of that commit at once: `range 529e666..afd7e0f`: exit 0, 49 files, 0 unexpected
hits; `tree afd7e0f`: exit 0, 4116 files, 0 unexpected hits. The lead replied that I carry on, with
my commits on top and this deviation in the proof. I did not rewrite or amend `afd7e0f`.

## Inputs (sha256)

| input | sha256 |
|---|---|
| `APPENDIX_B.md` (rev 2) | `fc846d631438808a780564f38122de722c9dde4a325f299ecc3c24c7410e8e34` (the SPEC's value) |
| `<planning>/evidence/appendix_b/table.json` | `476da85c1e944186a28f85ca9cabcc8718af2c3d868fd8eb57d7cd49cf33997b` |
| `structure_guard.py` | `eb664ac9774e155090c4433f13762afdacffbf1d91417c854cda613ae803465f` |
| `removed_candidate_paths.txt` | `ad70d93e…` (as in SHA256SUMS_resolve) |
| `si-closed-articles/FILES.csv` | `e0e0918a…` (matches its SHA256SUMS) |
| private guard `own_structures_guard.py` | `7405cc5e54d471971a6bd39e5d464fc416088a66090e38aa4815a9286e1a1510` |

The `SPEC_0x` files in SHA256SUMS_resolve_v2 do not match; they were edited and compiled and are
not inputs. The text of Appendix B in `RECIPE.md` equals `table.json`: 0 differences; a tampered
copy was detected.

## The clean folder (SPEC item: how made, 0 of 238 paths, opened files)

- Made twice (`clean1`, `clean2`) from `git archive 9e32f96` minus the 238 Liu/Cheong paths. No
  `.git`. `ETA_RXNCAT_SI_DIR` unset.
- 0 of 238 listed paths present in either folder; the presence control (a copy with one path put
  back) was detected.
- `python3 seeds.py --search` ran in each: both exit 0. The 35 starts are byte-identical between
  the two runs and equal to the earlier dev run; `recipe.json` with seeds is identical in all three.
- Network off was not possible: `unshare -rn` failed (`write failed /proc/self/uid_map: Operation
  not permitted`). **Deviation 2.** Substitute: both runs under `strace -f -e
  trace=openat,open,socket,connect,execve`: 0 `socket` or `connect` calls.
- Opened files: 300 in each run, the same set. Own script 1, own table 1, starts written 35,
  environment packages 173, Python standard library 72, system 15, environment config 2
  (`pyvenv.cfg` and the editable `src` directory), `/etc/localtime` among the system files. Other:
  empty. No old structure file was opened.

## The 35 starts

Seed (the first that passed), the forming distances the recipe sets (Å), the number of rules (all
met), and the sha256 prefix of the file. No coordinate. Full sha256s are in `starts.sha256`.

| file | seed | start distances (Å, from the recipe) | rules | sha256 (12) |
|---|---|---|---|---|
| TS1a_n.start1.xyz | 2 | 2.2, 2.2 | 4 | 67d5ecfc11a2 |
| TS1a_n.start2.xyz | 3 | 2.0, 2.0 | 4 | 651ebbb704e3 |
| TS1a_x.start1.xyz | 4 | 2.2, 2.2 | 4 | b233298cad25 |
| TS1a_x.start2.xyz | 2 | 2.0, 2.0 | 4 | 698a8ba1d6d8 |
| TS1b_n.start1.xyz | 4 | 2.2, 2.2 | 5 | b7fd7cf0876e |
| TS1b_n.start2.xyz | 7 | 2.0, 2.0 | 5 | 23620ca45f44 |
| TS1b_x.start1.xyz | 2 | 2.2, 2.2 | 5 | f847cbd9f56d |
| TS1b_x.start2.xyz | 5 | 2.0, 2.0 | 5 | 2cc02bdcdddc |
| TS3a.start1.xyz | 1 | 2.2, 2.2 | 3 | 8e9bdd22f1b3 |
| TS3a.start2.xyz | 2 | 2.0, 2.0 | 3 | c867a39cbac1 |
| TS4a.start1.xyz | 1 | 2.2, 2.2 | 3 | c17858d5a1ce |
| TS4a.start2.xyz | 2 | 2.0, 2.0 | 3 | 60d61394e873 |
| N_Anti_12.start1.xyz | 2 | 2.0, 1.6 | 5 | 4db3d220d650 |
| N_Anti_12.start2.xyz | 2 | 1.8, 1.6 | 5 | 07482f61f6d9 |
| O_Anti_10.start1.xyz | 2 | 2.0, 1.6 | 5 | 1c800008971f |
| O_Anti_10.start2.xyz | 1 | 1.8, 1.6 | 5 | dc9239661800 |
| O_Syn_11.start1.xyz | 1 | 2.0, 1.6 | 5 | 531b07aa4946 |
| O_Syn_11.start2.xyz | 1 | 1.8, 1.6 | 5 | 5bd5f39138cf |
| O_13.start1.xyz | 4 | 2.0 | 5 | 05533b9eaed7 |
| O_13.start2.xyz | 2 | 1.8 | 5 | db5cd57af84c |
| N_14_prime.start1.xyz | 1 | 2.0 | 5 | cbd2bfa3b35f |
| N_14_prime.start2.xyz | 1 | 1.8 | 5 | d96544e7adbf |
| N_14.start1.xyz | 1 | 2.0 | 5 | b0faa64f055e |
| N_14.start2.xyz | 1 | 1.8 | 5 | c64ca5d634d5 |
| cyclopentadiene.start.xyz | 1 | n/a | 1 | 2740fb7d83e6 |
| dimethoxybutadiene.start.xyz | 1 | n/a | 4 | cf3806b00be9 |
| dimethyltetrazine.start.xyz | 1 | n/a | 0 | bacd85785664 |
| bis_cf3_tetrazine.start.xyz | 1 | n/a | 0 | a83bf070e48a |
| cyclopropene.start.xyz | 1 | n/a | 1 | dd504a3c603f |
| cyclobutene.start.xyz | 1 | n/a | 2 | e31bf6f17baf |
| proline_enamine.start.xyz | 3 | n/a | 4 | 3fe6676446be |
| dimethylamine_enamine.start.xyz | 1 | n/a | 2 | 2287d621fd9a |
| nitrosobenzene.start.xyz | 1 | n/a | 1 | 581cc56db47d |
| P1a_n.start.xyz | 1 | n/a | 4 | 6e9f2ee0c43e |
| P1b_x.start.xyz | 1 | n/a | 5 | 001ef3d32470 |

Largest seed: 7 (limit 60). Torsions held at the edge of their ±1° target (for example 179 for 180)
are expected from the recipe's UFF passes.

## `--check`

`python3 tests/e2e/data/structures/seeds.py --check`: exit 0, "checked 35 starts; largest
difference 0.000000 A" (limit 0.001 Å). By F21 a GitHub runner on another processor may differ in
the last digits, so no test compares a regenerated coordinate with a committed one; `--check` is
run by hand.

## The two tests that must fail, and the rest

Host-line job `s0107-03-mutate2`, rc=0. Scratch copies of `seeds.py`, `recipe.json` and the starts,
mutated one at a time; the control (no mutation) passes 195. Each mutant makes at least one test
fail (PYTHONDONTWRITEBYTECODE=1; control run first):

| mutant | result | caught by |
|---|---|---|
| M1 sign rule always true | 12 failed | rule kinds; wrong-rule |
| M2 stereo check off | 1 failed | mirror image of the proline TS |
| M3 bond check off | 1 failed | broken bond and contact |
| M4 contact check off | 1 failed | broken bond and contact |
| M5 nearer rule inverted | 27 failed | committed start; rule kinds; wrong-rule |
| M6 closer rule inverted | 41 failed | committed start; rebuild; rule kinds; wrong-rule |
| M7 torsion target sign | 29 failed | committed start; rebuild; rule kinds; wrong-rule |
| M8 frame step off | 35 failed | rebuild |
| M9 recipe: one sign flipped | 6 failed | committed start; wrong-rule |
| M10 recipe: one H swapped | 6 failed | committed start; wrong-rule |
| M11 a start file corrupted | 1 failed | sha256 list |
| M12 a start mirrored | 5 failed | committed start; own result rule; mirror; sha256 list; wrong-rule |
| M13 a seed recorded wrong | 1 failed | rebuild |

**Finding (M8).** The first run of this job did not catch M8: the frame test read only the
committed files, so a build with the frame step off passed. I added the frame assertion to the
rebuild test (`df21858`) and reran all of M1 to M13: every one is caught.

## Private scans

Guard (`7405cc5e…`; not committed). Fixed expected counts, a wrong count exits 2 (tested):
Liu2013 179 files / 132 ids / 71697 atom rows; Cheong2004 59 / 56 / 56623; Paton2011 4 / 4 / 220;
CPA 36 / 31 / 136937; 23 paper files for the distance rule. Rules: path, id (git blob), atoms (3 or
more matching rows, Å and bohr), distances (same element order, max pair-distance difference below
0.002 Å).

Planted files (scratch git repo, `range` and `text` modes), all hit: a renamed copy (id and
distances); a turned copy (distances only, 0 atom rows); an old result (atoms, Cheong); a renamed
Paton file (id); a Paton file with a comment line changed (atoms); a renamed file with a changed
comment (Cheong atoms and distances). A wrong fingerprint count exits 2.

Results (counts, path groups):
- **Final HEAD:** `range . HEAD 529e666`: exit 0, 50 files, 0 unexpected hits. `tree . HEAD`:
  exit 0, 4116 files judged, 0 unexpected hits (expected path hits: 59 Cheong, 179 Liu; distance
  hits 23: the paper files themselves, Liu and Cheong scoped until `--whole-tree`).
- **F18, HEAD (at 4078 files before afd7e0f), main and the 17 tags v0.1.0 to v0.10.6:** exit 0, 0
  unexpected hits on every ref. Path-group hits only: Liu and Cheong paths and their 23 distance
  hits; CPA paths from v0.3.0 on; Paton paths (4) from v0.5.0 on; main shows CPA 36 id hits and 1
  atom hit (withdrawn files still on main at `816c355`), and v0.10.1 shows CPA id and atom hits of
  the same kind.
- **Every file this slice adds** (the 35 starts, `recipe.json`, `starts.sha256`, `seeds.py`,
  `RECIPE.md`, `test_own_structures.py`), text scan: 0 hits. This proof file is scanned in `text`
  mode after it is written: 0 hits (see the hand-back).

## Suites (host line, 4096 MB, resubmit on 75 or 3; `TMPDIR`, `ETA_RXNCAT_XTB` as ordered)

Both ran on the staged tree `ac05dfb…` that `afd7e0f` committed (**deviation 10**: the later
`df21858` changes only the test file, which was run again, 195 passed).

| suite | job | rc | totals | slice 02 | difference |
|---|---|---|---|---|---|
| main environment with the SI folder | `s0107-03-extras` | 0 | 6231 passed, 1 skipped, 267 deselected, 1393.81 s | 6036 p, 1 s | +195 passed, same single skip (the torch-installed `test_cli.py` case) |
| no-extras environment, no SI folder (`env -u ETA_RXNCAT_SI_DIR`, `uv sync --frozen`, then the project installed `--no-deps -e`) | `s0107-03-noextras` | 0 | 6091 passed, 141 skipped, 267 deselected, 1113.87 s | 5896 p, 141 s | +195 passed, 0 new skips (same SI-not-supplied lines) |

Targeted file, SI unset: `tests/unit/test_own_structures.py`: 195 passed.

## Gates (run on the tree before `df21858` and again after it)

| gate | command | exit |
|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 |
| ruff format oracle | `uv run --no-sync ruff format --check --extend-exclude spec/archive,spec/process .` | 0 (1746 files) |
| mypy | `uv run --no-sync mypy` | 0 (116 files) |
| lore | `python3 .agents/scripts/hyper_lore.py validate` | 0 |
| spec lint | `python3 .agents/scripts/hyper_spec.py lint missions/release-0.10.7/slices/03-recipe-starts` | 0 |
| scrub | `python3 tools/publish_scrub.py` | 0 (4115 files, 0 violations) before the proof; rerun after, see the hand-back |
| stories | `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` | 1: "uncovered stories: US7, US8" (slice 06, held). **The lead's named deviation.** |

Updater, once, after `df21858`: `hypergraph_updater.py --from-diff 529e666… --apply --slice
OPR.0.10.7.3 --json`: exit 0. Dirty nodes: `eta_rxncat_scaffold`, `eta_rxncat_species_runner`.
Blast radius: casestudy, cli, integration, reporting, review, scaffold, scheduler, selectivity,
species_runner. `unmapped`: the three untracked `.claude/settings.local.json.bak-*` files,
`lore/CANON.md`, `lore/MAP.md`, `lore/canon/ADR-0112.md`, the mission and slice PROGRESS and SPEC
files, and untracked paths under `spec/archive/`. I listed only the names; I did not open any.

## Other deviations and findings, for the auditor

3. RDKit ignores the bounds matrix for a molecule with several fragments, so the recipe's bounds
   step does nothing for the two-fragment TSs. I kept the call as the recipe writes it and
   silenced the warning. With explicit smoothing and `embedFragmentsSeparately=False` the embedding
   was infeasible at 2.0 Å, so the embed uses RDKit's defaults.
4. The result rules ("What a search result must meet") are not in `table.json`; they are in the
   test file (`RESULT_RULES`).
5. The Liu or Cheong assignment of each molecule in the `RECIPE.md` header came from the paper and
   path metadata of `FILES.csv`, not from a structure.
6. `RECIPE.md` section 1 holds a "1.68 to 2.16 Å" range from a staying SOURCES.md; committed as the
   recipe stands, and flagged to the lead.
7. `seeds.py --search` rewrites `recipe.json` in place (the seeds are recorded there).
8. `ensure-node --from-spec` added the new test to the node `eta_rxncat_species_runner`; the glob
   `tests/e2e/data/structures/**` was skipped as already covered by `tests/e2e/**`; nothing was
   dropped.
9. The order of the H swaps is `itertools.product((False, True))` over the table's CH2 groups.
10. See Suites.

A free-standing `pytest` of 0.91 s on the new file was run outside the host line for a quick check;
the heavy runs all went through the line. Lease runs: `job=s0107-03-mutate2 rc=0`,
`job=s0107-03-extras rc=0`, `job=s0107-03-noextras rc=0`; the first mutation job
(`job=s0107-03-mutate`, rc=1) stopped on M8 as above.
