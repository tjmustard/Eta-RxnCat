---
slice: OPR.0.10.1.5
candidate_sha: 2e82d10
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full suites exit 0 in both numpy forks;
  windowless exports byte-equal to 7b55c8d"
---

# Slice 05 builder evidence (not a QA verdict)

Code commit `2e82d10`, Start `7b55c8d`. `45a6df7` (the lead's slice 06 spec commit) landed during
the build, is inside `Start..2e82d10` and is not this slice's work. Offline only: no engine was run.

## Runner tests and refusals (requirements 2, 4)

`tests/unit/test_tutorial_runner.py`: extraction order; other `eta-run` fence forms and unterminated
fences refused; a block that leaves the scratch directory refused before any block runs; non-zero
exit recorded and stops the run; a changed command fails; a gated `fail` fails (compare exit 1 and
the assertion names `K1`). Real `case check` block passes on the committed case. Blocks 2 to 5 run
verbatim on a fake-engine toy plan through an `eta-rxncat` shim.

## Tutorial, fenced blocks, citations (requirement 1)

`docs/tutorials/cpa-aza-cope.md`. Five `sh eta-run` blocks: `case check`, `run` (UMA plan),
`summary`, `case compare`, then a Python block calling `export_scheduler_run(...,
case_comparison=...)` and `write_review_bundle` (the bundle step). The setup block is plain `sh`.
Cited: 10.1039/d0ob02458a, 10.52202/085713-4310, arXiv:2505.08762, 10.1021/acs.jctc.8b01176,
10.1021/acs.jctc.1c00471, 10.1002/chem.201200497.

## E2E collection (requirement 3)

`uv run --no-sync pytest tests/e2e/test_case_studies.py --collect-only -q -m e2e`: one test,
`test_the_case_tutorial[cpa-aza-cope-falcone2021]`. Not run on an engine.

## RunData and case page (requirements 5, 6)

`tests/unit/review/test_case_section.py`: schema 1, `case` omitted when absent and no other change;
reads back; committed documents (M12 stubs, v0.8.0 fixtures, `data/v090_toy_run_data.json`) read
with no case; a malformed mapping is refused; `review` imports no `casestudy`; links only to targets
on the page; CSP string, script list and assets equal to `7b55c8d`. One-off: 31 documents without a
case give identical bundle manifests from `7b55c8d` and the new source.

## Forming window (requirement 7)

`tests/unit/review/test_export_forming_window.py`: in window with it and out without it on one
record; two fallback templates each judged with its own window; a grafted candidate plan's template
takes the window of that plan (none gives the defaults). Grafted ruling applied: slice 03's audit,
"the window of the plan that produced the record", read through `bind_plan`; the dropped base-plan
window in `plan_from_candidate` is not changed.

Byte equality: the 8 v0.9.0 fixture runs (exported over an empty store; no v0.9.0 store is
committed) and 2 fake-engine runs with rows gave `cmp`-equal bytes from `7b55c8d` and the new
source. The 8 fixture hashes are pinned in the test.

## Checks

- Full suites through `hacf-host.py job run --rig eta-rxncat-hacf --ram-mb 4096`, in-slot host check
  ok, on HEAD `45a6df7` plus the staged files that became `2e82d10`:
  - extras fork (numpy 2.4.6), job `exec1015-extras`: 4533 passed, 1 skipped, 249 deselected, exit 0.
  - no-extras fork (numpy 2.5.5, scratch venv, removed), job `exec1015-noextras`: 4530 passed,
    4 skipped, 249 deselected, exit 0.
- `ruff check .` 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude
  spec/process` 0; `mypy` 0 (109 files); `python3 tools/publish_scrub.py` 0 (3398 files);
  `hyper_spec.py lint` ok.

## Ledger

- `hyper_codegraph.py index`: `index: ok` (Task 1 and again before the updater).
- `ensure-node --from-spec`: exit 0; skipped `tests/unit/**` and three files owned by other nodes;
  appended the schema file and `spec/compiled/architecture.yml` to `eta_rxncat_review`.
- `ensure-node --id eta_rxncat_review --files <the previous list + the schema>`: exit 0; drops only
  the `architecture.yml` entry that the first call had just added.
- `hypergraph_updater.py --from-diff 7b55c8d --apply --slice OPR.0.10.1.5 --json`: exit 0, once.
  Dirty: review, scaffold, species_runner. Radius adds casestudy, cli, integration, reporting,
  scheduler, selectivity. `lore_stale_candidates`: none. Unmapped of this slice:
  `tests/unit/test_tutorial_runner.py` (mission files, backups and `spec/` paths also listed).
- Slice 04 (in audit alongside) is affected: the updater moved `eta_rxncat_casestudy` from `dirty`
  to `needs_review` and moved `last_slice` from OPR.0.10.1.4 to OPR.0.10.1.5 on the shared radius.
  Not hand-edited.

## For the auditor to rule on

1. The case mapping is `case_comparison.json` plus `title` and `licence_note`, rows optionally with
   `node_ids`: the comparison file holds none of the three and `CaseView` names all. A missing
   `title` or `licence_note` is an `ExportError`. `CaseView.citations` are the file's `references`.
2. `RecordRun.validation_by_template` is new (omitted when empty): one `validation` cannot give
   fallback templates different windows. `validation` is set when all of a run's templates share one.
3. `_window_options` repeats `with_forming_window`'s substitution (it takes a `TSRecipe`); a test
   pins the two equal.
4. E2E: a gated comparison that compare downgraded (`unconfirmed_not_gated`) only has to be present.
5. Tutorial figure -2.48 (gas-lowest TSs) comes from mission R14 only; it is in neither `case.yaml`,
   the PM record nor the literature table.
6. The tutorial's bundle step is Python because no CLI command takes a scheduler run and a
   comparison; `cli.py` is not in the slice's touches.
7. The `cd` refusal reads the block text (static), so a computed target is refused too.
8. Case page links: structure (candidate section), frequencies, topology; a species node is matched
   to a mode table by the species id naming it. Anchors are written only when a case exists.
9. `data/v090_toy_run_data.json` is a new test data file: a v0.9.0-code (`7b55c8d`) export of a
   fake-engine run, because no v0.9.0 `run_data.json` is committed.
10. Process: one scratch edit script was written but never run (edits were made with Edit/Write);
    one `ruff format` rewrote edited files in place.
