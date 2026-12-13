---
slice: OPR.0.10.6.3
candidate_sha: 869a2113e77fd460d3021c9ea84071cc8546f743
artifact_type: guard
verdict: CLEAR
money_evidence: full suite 5949 passed 1 skipped (extras) and 5946 passed 4
  skipped (no extras), exit 0; case check 0; no existing pin moved; format
  oracle fixed after the run, then exit 0
---


# Builder evidence: OPR.0.10.6.3 the Ir case (offline)

Start `496291e6366f79a42ea00fd02da3bc9232c0ec95`, build commit `869a211`. Builder evidence, not a QA verdict. No engine ran, no `src/` file changed, no dependency was added, no third-party code was read. Scratch: `<scratch>`; nothing from it is committed. `<planning>` is the lead's folder `drafts/v0.10.6-ir/`.

## 1. Input check and licence

- `sha256sum SHA256SUMS` in `<planning>/slice03-inputs/`: `29f1b78b3cd8533cd283d70d5ac0abeb0a868a2ceb75f1789f548868181af393`; `sha256sum -c SHA256SUMS`: exit 0, all OK.
- Licence, read before any coordinate was copied: `https://api.crossref.org/works/10.1021/acs.organomet.1c00450`, 2026-12-13T18:25Z, field `license[0].URL` = `https://creativecommons.org/licenses/by/4.0/` (content-version `unspecified`). OpenAlex and the article's "© 2021 The Authors" line are as the SPEC records them (not re-read).
- The copied `xyz/*.xyz` were compared with the SI's plain-text geometry file: same symbols and coordinates for all four; that file holds 67 structures; the copies have no CR.
- Energies, two separate readings (a shell `unzip -p | grep`, and a Python parser): equal quotes, and sha256 equal to resolve's prototype.

## 2. `case check`

`eta-rxncat case check tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/case.yaml`: exit 0, `OK`. Before the README entry existed it gave one finding, `doi_not_in_readme: faiges2021` (exit 1).

## 3. The nine V values

| Value (R - S, kcal/mol) | Stated | Recomputed |
|---|---|---|
| V1 paper | +4.248 | +4.2480 |
| V2 paper | -1.226 | -1.2256 |
| V3 paper | +5.474 | +5.4736 |
| V1 UMA, paper geometry | +3.567 | +3.5674 |
| V2 UMA, paper geometry | -1.399 | -1.3992 |
| V3 UMA, paper geometry | +4.966 | +4.9666 |
| V1 UMA relaxed | +3.492 | +3.4916 |
| V2 UMA relaxed | -0.788 | -0.788 |
| V3 UMA relaxed | +4.280 | +4.280 |

V3 at the paper's geometry reads +4.966 as the difference of the rounded V1 and V2 (the SPEC's figure); the unrounded difference is 4.9666. `L1_R.json` says which it uses.

## 4. Pins

Added: `CASE_DUMP_SHA256` one entry (`f876950e...`), `PLAN_SHA256_V0106` (`f8f1d8e79f7c88b9`) inside `LATER_PLAN_SHA256`, and one row in `PINS` (3 frozen-atom sets equal to the three cores, 18 keys). `git diff 496291e..869a211` over the three pin tests removes two lines, both docstring sentences that were extended; no pin line changed. Computing every plan's table without the new row gave exactly the old `PINS`.

## 5. The offline tutorial test

`tests/unit/casestudy/test_ir_tutorial.py`: all five blocks run verbatim on the fake engine (block 1 on the committed case, blocks 2 to 5 on a toy plan with the three node ids and V1 unconfirmed in the test copy only); the report has the one row `V1`. With `test_ir_case.py`, `test_case_dump_pins.py` and `test_references.py`, through the line: exit 0, 49 passed, 2 skipped (the NHC dumps, SI not supplied).

## 6. Gates

`python3 <rig spec>/bin/hacf-host.py job run --job exec0106-03-gates --rig eta-rxncat-hacf --ram-mb 4096 --wait-s 3600 -- bash <scratch>/gates-job.sh`: see the exits below. Host check ok. Run on Start with the slice staged.

| Command | Exit | Seen |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | **1** | one file, `test_ir_case.py`, one line |
| `uv run --no-sync mypy` | 0 | 116 source files |
| `uv run --no-sync pytest -q -p no:cacheprovider -rs` (extras) | 0 | 5949 passed, 1 skipped, 273 deselected; 18:08; peak RSS 2,769,492 kB |
| `<scratch>/noextras/bin/python -m pytest -q -p no:cacheprovider -rs` | 0 | 5946 passed, 4 skipped, 273 deselected; 15:04; peak RSS 2,077,816 kB |
| `python3 tools/publish_scrub.py` | 0 | 5208 tracked files, 0 violations |

The format failure was then fixed with `ruff format` on that file (a line join, no token changed). After it: `ruff check` 0, the format oracle 0 (1657 files), and the four test files of section 5 through the line, exit 0. The two full suites were not re-run after the line join. The scrub gave 0 again before the build commit.

## Ledger and lore

- `hyper_codegraph.py index`: `index: ok`, exit 0, at Start and before the updater.
- `hyper_ledger.py ensure-node --from-spec`: exit 0, `eta_rxncat_species_runner: written`; files 25 to 26 (`test_shipped_plan_keys_v0106.py` added, none removed). The glob touch was skipped; `tests/e2e/**` already covers the case directory.
- `hypergraph_updater.py --from-diff 496291e --apply --slice OPR.0.10.6.3 --json`, run once after the build commit: exit 0. Dirty: `eta_rxncat_casestudy`, `_core`, `_scaffold`, `_species_runner`; 21-node radius; code graph ok. `unmapped` is the mission and slice records, the ledger, and untracked or ignored-by-design files (`spec/archive/`, `spec/process/`, three `.bak` settings files, `tests/test_hacf_readme.py`, `uma_LICENSE.txt`). It marked `STORY-0007` stale (written by the script, staged as written).

## Deviations for the auditor

1. **Lead grant (queue note, 12-13 18:27Z):** `L1_R.json` point 4 and the tutorial say that the missing check value follows from ADR-0094 as it stands, and that TJ decided on 12-08 to judge a TS by its imaginary mode only, with his words. No value under that rule is written or given.
2. The energies are in the SI's plain-text geometry file only, not in its document file or the article, so that file was the "SI text" transcribed. No file name is committed.
3. The prototype graph's placeholder `name: ir_faiges2021_scratch` became `ir_faiges2021`. The graph and plan are otherwise the prototype's, with a comment header.
4. The first targeted run of the two new test files (25 passed, 3 s) was a direct `pytest`, not through the host line. Every later run went through it.
5. The format oracle failed in the full run and was fixed afterwards without re-running the full suites (section 6).
6. `L1_R`'s relaxed energy (-3317.680854729714) is in no input file; it was confirmed present in the M-1b run store (read-only).
7. Attempt 1's figures (218.2, 139.0, 75 frames, 0.347) come from the red-team report and `M1_RULE.md`, and attempt 2's from `verdict.json`, `scan.json` and `M1B_PLAN.md`.
