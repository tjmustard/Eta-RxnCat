---
slice: OPR.0.10.1.7
candidate_sha: dc1b324
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy, scrub exit 0;
  pytest 4562 (extras) and 4559 (no extras) passed at f35df3c; no engine run"
---


# Execute proof: OPR.0.10.1.7, release files, design export and verdict

Builder record, not a QA verdict. `Start` is `5092806` (the promotion of TJ's Phase 3). Commits:
`2545ba8` (version, README, CHANGELOG, DISCREPANCIES, doc fixes, design export, test pins),
`f35df3c` (Wang 2020 in README References), `dc1b324` (verdict); the ledger flags, progress rows,
notes and this proof follow as the closing commit. No engine run, push, tag or promotion. Every ΔG,
ΔG‡ and ΔΔG‡ of eta is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497.

## Version (requirement 1)

`pyproject.toml`, `src/eta_rxncat/__init__.py`: 0.9.0 to 0.10.1. `uv lock` (exit 0) changed one
line of `uv.lock`, the eta-rxncat package version. The main `.venv` was not synced (numpy 2.4.6
before and after; its installed metadata is older than the source and no test depends on it).

## README, CHANGELOG, DISCREPANCIES (requirements 2, 3, 13)

README: pitch line, badge, "What is" sentence, `### Case studies (v0.10.1)` under Features linking
the tutorial, Roadmap Built line, the v0.10.1 sub-bullet out of Planned, and a Wang 2020 References
entry (`git show 2545ba8 f35df3c -- README.md`). CHANGELOG `[0.10.1]` has TJ's answer verbatim,
Q-V1, the results table and five Known issues: the SPEC's four and TJ's observation. DV-01 to DV-09
are `resolved` with their slices. `test_references.py` green at `f35df3c`.

TJ's A-1 distances were checked against committed files before quoting: the case XYZ (SI) and the
A-1 frequency geometry in `tests/fixtures/v0.10.1/review/run_data.json`, mapped from
`AddHs(SMILES)` to SI order by matching the graph template's coordinates. C5-C10 3.356 to 3.645,
N7-H13 1.676 to 1.605, H13-O31 1.020 to 1.024 Å: all as given. For the "TS and B-1 stay close"
remark: TS-1-major C5-C10 1.813 to 1.725 and H13-O31 1.867 to 1.720; TS-1-minor 1.770 to 1.784;
B-1 within 0.025 Å on the four distances measured. The remark is recorded as TJ's.

## Design export (requirement 4)

`python3 tools/publish_scrub.py export <drafts>/Draft_PRD.md docs/prd/v0.10.1/design/Draft_PRD.md`
and the same for `RedTeam_Report.md`: exit 0 each. The sources are the precompile drafts, whose
sha256 equal the two in the mission NOTES.md (`ce06a543…be98`, `64d8dfd3…0657`). No `.pdf` string
in either copy. One hand edit: a doubled backtick before `<planning>` in `Draft_PRD.md` that would
have hidden the placeholder on GitHub. No bare placeholder remains outside code spans.

## Suites and checks (requirement 5)

See `docs/prd/v0.10.1/VERDICT.md`. Each suite was one job,
`hacf-host.py job run --job s07-<extras|noextras> --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c
'python3 <hostcheck> && <suite>'`, job exit 0 at `f35df3c`; in-slot host checks ok
(MemAvailable 18651 and 18133 MB). Extras: 4562 passed, 1 skipped. No extras: 4559 passed,
4 skipped. First run at `2545ba8`: both exit 1 on `test_every_cited_doi_is_in_the_readme_references`.
Logs under `<home>/.cache/eta-rxncat-tmp/exec0101-07/`. `ruff check`, the format oracle, `mypy`,
`publish_scrub.py` and `--range 5092806..HEAD` exit 0.

## Audit doc fixes (requirements 6 to 12)

- `git show 2545ba8` holds the diffs of SOURCES.md, the tutorial, POLICY.md, licence-inventory.md
  and `run_plan.py` (docstring lines only: "seven" to "eight", "twelve" to "thirteen"; counted:
  five refusals at load, eight in `bind_plan`).
- `grep -n unconfirmed SOURCES.md`: no match. `grep -n '2\.48' docs/tutorials/cpa-aza-cope.md`: no
  match. "the gas-lowest TS-1 conformers" is at line 190 of the tutorial.
- `tests/unit/test_tutorial_runner.py` and `tests/unit/casestudy` pass; `eta-rxncat case check`
  exit 0.
- `git diff --stat 5092806 HEAD -- tests/candidate_outputs tests/fixtures`: empty.

## Ledger

`hyper_codegraph.py index`: `index: ok` (Task 1 and again before the updater). `ensure-node
--from-spec`: exit 0; skipped the `docs/prd/v0.10.1/**` glob and two paths owned by other nodes; it
appended the tutorial, POLICY.md and `spec/compiled/architecture.yml` to `eta_rxncat_scaffold`.
`ensure-node --id eta_rxncat_scaffold --files <the list without the ledger path>`: exit 0 (41 to 40
entries; the two doc paths stay). The node's description still says 0.9.0, left to the audit.
`hypergraph_updater.py --from-diff 5092806 --apply --slice OPR.0.10.1.7 --json`: exit 0, once. Dirty:
cli, scaffold, scheduler, species_runner. Radius: casestudy, cli, engines, integration, reporting,
review, scaffold, scheduler, selectivity, species_runner. `lore_stale_candidates`: none. `unmapped`:
the three mission files, the ledger, and untracked files that were there before.

## For the auditor to rule on

1. Lead ruling A (row qitem answered 15:41Z): `tests/unit/test_identity.py` gives a 0.10.x version
   0.9.0's Roadmap position, changes the `0.10.0` and `0.10.1` pins from -1 to 8, adds a `0.11.0`
   pin and `test_version_identity_0101_readme`; `tests/unit/test_package.py` pins 0.10.1. Both
   files are outside the slice's touches.
2. TJ then added a v0.10.0 below this release. Item 1's comment and rule, the README Roadmap and
   the CHANGELOG order need revisiting at the rebase; nothing was changed for it here.
3. The verdict is a hand-written `docs/prd/v0.10.1/VERDICT.md`: there is no generator for it, and
   the derived acceptance record was not edited.
4. The README Roadmap no longer lists Wang 2020; it is now a References entry saying no data is
   taken from it.
5. The export read the precompile drafts, not the archive, and has the one hand edit above.
6. The oracle says `uv run --no-sync pytest`; the no-extras suite ran as the scratch venv's
   `python -m pytest`.
7. Not changed: the tutorial's "The GFN2 plan" paragraph speaks of the pre-build wall-time outcome;
   the release run gave `no_reaction_mode` (CHANGELOG Known issues).
