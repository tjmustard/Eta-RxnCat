---
slice: OPR.0.10.2.4
candidate_sha: 952aa0d
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: new seeds-only cap test passes; M1-M3 as
  the spec predicts; both numpy forks exit 0"
---

# Slice 04 builder evidence (not a QA verdict)

Code commit `952aa0d`, Start `c776166`. CPU only: no engine was run. `<scratch>` is the builder's
scratch directory under `<home>`.

## Requirements 1, 2: the guard

`git show 952aa0d -- src/eta_rxncat/orchestrator/ts_ensemble.py`: 14 lines added, 8 removed (two of
the added lines are comments, two are the docstring). The cited lines were unchanged at Start.

- `table = None`; `permutations_and_atoms` and its `DedupCappedError` -> `dedup_capped` run only
  under `not options.seeds_only_bool`, at the same point as before (after the face checks, before
  CREST and `search_ts_samples`).
- `rmsd()` asserts the table exists.
- The `run_ts_ensemble` docstring now says the cap does not apply to a seeds-only ensemble.
- The cap, its default, every option, plan and value are unchanged.

## Requirement 3: test and mutations

New test:
`tests/unit/orchestrator/test_seeds_only_window.py::test_a_seeds_only_ensemble_past_the_automorphism_cap_keeps_its_seed`.
It first asserts the premise (`permutations_and_atoms` on the toy seed graph raises
`DedupCappedError` at cap 1).

Each run is in a worktree at `c776166` holding the new test, main `.venv` python with
`PYTHONPATH=<wt>/src`, `pytest -q -p no:cacheprovider --tb=line <new test>
tests/unit/orchestrator/test_frozen_atoms.py::test_a_capped_ts_seed_fails_dedup_capped`
(M1 was also run first with `-k past_the_automorphism_cap`, exit 1).

| Run | `ts_ensemble.py` | Exit | New test | Capped test (unchanged) |
|---|---|---|---|---|
| M1 | as at `c776166` | 1 | fails: `dedup_capped` | passes |
| M2 | fix with the guard removed (`if True:`) | 1 | fails: `dedup_capped` | passes |
| M3 | build deferred to the first `rmsd()` call | 1 | passes | fails: uncaught `DedupCappedError` |
| fixed | as committed | 0 | passes | passes |

M3 behaves as the spec's reading says. `test_frozen_atoms.py` is not in the diff.

## Requirement 4: CHANGELOG

`git show 952aa0d -- CHANGELOG.md`: a new `## [Unreleased]` block above `[0.10.1]` with one
`### Fixed` line and one `### Changed` line (the scope change, TJ 2026-12-05; the heavy-atom-only
permutations fix named as planned for v0.11.0).

## Requirement 5: oracle, suites, scrub, updater

On the tree that became `952aa0d`:
`uv run --no-sync ruff check .` 0;
`uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` 0
(1369 files); `uv run --no-sync mypy` 0 (112 files); `python3 tools/publish_scrub.py` 0
(4275 files, 0 violations; the new lines were staged). The orchestrator unit tests ran as part of
the full suites; no separate orchestrator-only run was made.

Both full suites through the host line, host check first and blocking inside the slot:

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <job> \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> || exit 3; <command>'
```

| Job | Command | job exit | Result | Host check |
|---|---|---|---|---|
| v0102-s04-suite (ended 04:29Z) | `uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | 5198 passed, 1 skipped, 256 deselected | ok, 15098 MB |
| v0102-s04-suite-none (ended 04:40Z) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5195 passed, 4 skipped, 256 deselected | ok, 15864 MB |

Neither submit returned 75 or 3.

After the code commit:
- `hyper_codegraph.py index --if-stale`: exit 0, `c776166 -> 952aa0d`.
- `hypergraph_updater.py --from-diff c776166 --apply --slice OPR.0.10.2.4 --json`: exit 0, run once.
  Nodes dirty: `eta_rxncat_scaffold`, `eta_rxncat_selectivity`, `eta_rxncat_species_runner`.
  Radius: casestudy, cli, integration, reporting, review, scaffold, scheduler, selectivity,
  species_runner. `unmapped`: the mission progress files, the spec file and untracked files that
  were already in the work tree. Lore: ADR-0092 marked stale.
- `hyper_ledger.py ensure-node --from-spec <spec>` (before the updater): exit 0, `no change`; it
  skipped the test file (owned by `eta_rxncat_species_runner`) and `CHANGELOG.md` (owned by
  `eta_rxncat_scaffold`). The selectivity node's `files` are unchanged.

## For the auditor to rule on

1. The line count is 14 added, 8 removed, against the spec's "about 10 lines".
2. The docstring sentence is not named by the spec.
3. The orchestrator unit tests were not run on their own (they are in both full suites).
4. The hyper-execute step 4 orientation sub-agent was not used; the files were read directly.
5. The updater marked ADR-0092 stale (impact); it is not approved or edited here.
