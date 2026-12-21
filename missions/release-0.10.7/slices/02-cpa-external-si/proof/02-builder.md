---
slice: OPR.0.10.7.2
candidate_sha: 59f26b8efc37bf724267008e4b2af3bb95c2d3c9
artifact_type: guard
verdict: CLEAR
money_evidence: "old CPA graph on the withdrawn list (33 entries); scrub refuses 37 of 37 under new names; suites 6036p/1s and 5896p/141s; guard 0 hits"
---

# Builder proof, OPR.0.10.7.2, fix round 1: the scrub refuses the old CPA graph

Audit FAIL, iteration 1 of 5, on `816c355..d39d526`; lead ruling 2026-12-20 19:50Z. Fix commit `59f26b8` (on `d39d526`). No coordinate was printed; files were compared by sha256 only. `<scratch>` is a folder outside the repository.

## 1. What changed

Three files, plus the records the audit left uncommitted (slice `SPEC.md` status, slice and mission `PROGRESS.md`), committed with this round.

- `tests/withdrawn.sha256`: one line added, the sha256 of the old `graph/cpa.graph.yaml` (the `816c355` blob, which holds all four geometries): `fe8754d3f651cae60b97463406e4799751c5d8db6b67ffca55a931ea66ea6478`, with the repository-relative path under `e2e/data/cases/cpa-aza-cope-falcone2021/graph/`. The group's comment now says "the old bond graph and the calculated files".
- `tests/unit/test_publish_scrub.py`: the same sha256 in the `2026-12-20: DOI 10.1039/d0ob02458a` `WITHDRAWN` group.
- `docs/case-studies/POLICY.md`: the first sentence of the external-SI paragraph. It now says a case is an external-SI case, its source kept out of git, when the source's licence does not allow redistribution or when TJ decides to keep it out. The sentence on CPA that follows is unchanged.

## 2. SPEC defect and stated deviation

SPEC section 5 counts 32 withdrawn entries for this slice. Mini-requirement 7 (all 37 files refused at the old path and under a new name) needs 33: the 32 calculated files and the old graph. The list is now 33 entries (28 unique sha256, since five calculated files share content). Lead ruling: the count in section 5 is a SPEC defect; MR-7 is the intent. Not edited in the SPEC (the audit owns it).

Where the number appears: `CHANGELOG.md` says "32 calculated files" for the files removed; that count is true and the graph is named beside it, so it stays. No other text, test or record describes the list's length. The first proof (`01-builder.md` section 8) says 27 unique of 32; the round's figures are 28 of 33.

POLICY check: ADR-0099, `lore/CANON.md` and `casestudy/si.py` define the external-SI case in general ("a case whose source does not allow redistribution"); they say nothing of CPA and are not edited (ADRs and `src/` are off limits). No other text repeats the claim about CPA.

## 3. The scrub on all 37 (the auditor's way)

`<scratch>/probe37.py`: a throwaway worktree at `59f26b8` (removed after); the 37 blobs taken from `816c355` and written as bytes, never printed; `git add -f`; `python3 tools/publish_scrub.py`.

| case | exit | refusals |
|---|---|---|
| all 37 at their old paths | 1 | 37 `external_si_path` |
| all 37 as `tests/probe/renamed-<n>.dat` | 1 | **37** `external_si_content` (was 36) |
| clean tree after removing them | 0 | 0 |

The 37 blobs hold 32 distinct contents (five repeat another file's bytes); each content is refused.

## 4. Suites on `59f26b8`

Each its own host-line job, 4096 MB, host check first, `TMPDIR` on disk.

- With extras: exit 0, **6036 passed, 1 skipped** (the torch-installed case; 0 CPA, NHC, Ir skips). Held 1134.6 s, peak 2779 MB.
- No extras (`uv sync --frozen` scratch environment, `ETA_RXNCAT_SI_DIR` unset): exit 0, **5896 passed, 141 skipped**. The skip lines are identical to the first round's (`diff` exit 0). Held 919.6 s, peak 1696 MB.
- Targeted, `tests/unit/test_publish_scrub.py` and `tests/unit/test_dump_stability.py`: job `s0107-02-r1-targeted2`, exit 0, **401 passed, 8 skipped** (no SI set: the 8 are the CPA, NHC and Ir `SI not supplied` skips of `test_dump_stability.py`). Held 30.7 s, peak 283 MB.
- The first targeted job (`s0107-02-r1-targeted`) exited 4 and collected nothing: my command ran from my home folder, so the paths did not resolve. A setup fault of mine, not a verdict; the rerun is the one above.

## 5. Gates on `59f26b8`

| check | command | exit | result |
|---|---|---|---|
| ruff | `uv run --no-sync ruff check .` | 0 | passed |
| format oracle | `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1731 files formatted |
| mypy | `uv run --no-sync mypy` | 0 | 116 source files |
| lore | `python3 .agents/scripts/hyper_lore.py validate` | 0 | ok; the two anchor warnings from earlier slices |
| scrub | `python3 tools/publish_scrub.py` | 0 | 4060 tracked files, 0 violations |
| spec lint | `python3 .agents/scripts/hyper_spec.py lint missions/release-0.10.7/slices/02-cpa-external-si` | 0 | ok |
| stories | `python3 .agents/scripts/hyper_stories.py --mission missions/release-0.10.7 --require` | 1 | `uncovered stories: US2, US5, US7, US8` (named deviation) |
| private guard, tree | `structure_guard.py tree . <si> <paths> HEAD` | 0 | 36 files, 31 ids, 136937 atom rows, 1119 paths; hits 0/0/0 on 4060 files |
| private guard, range | `structure_guard.py range . <si> <paths> HEAD 816c355` | 0 | hits 0/0/0; 40 files in the range |

## 6. Ledger and notes

`ensure-node` and the updater were not run again (the updater runs once per slice; a rerun marks phantom nodes dirty). The three files of this round belong to `eta_rxncat_scaffold`, already flagged by the first run. Progress events: `executing` at the start of the round, `executed` at its end. Not pushed.
