---
slice: OPR.0.10.1.6
candidate_sha: 6fe965d
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: UMA E2E 1 passed 0 skipped, K1 and K2
  pass, full suites exit 0 in both numpy forks"
---

# Slice 06 builder evidence (not a QA verdict)

Start `d7cc14d`. Commits: `66afb9c` (case.yaml confirmations), `bad362c` (recorder and tests),
`8ad7883` (candidates only), `6fe965d` (acceptance record). `63723c5` (slice 04 close-out) landed
inside `Start..6fe965d` and is not this slice's work. Paths use `<home>`; `<S>` is the builder's
scratch directory under `<home>/.cache/eta-rxncat-tmp/`.

Falcone and Grayson, DOI 10.1039/d0ob02458a. Every free energy is quasi-RRHO: Grimme, Chem. Eur.
J. 2012, 18, 9955, DOI 10.1002/chem.201200497.

## Confirmations (requirement 0)

- `case.yaml` diff in `66afb9c` (+46 −15): 15 blocks `status: unconfirmed` become `status:
  confirmed` / `confirmed_on: 2026-12-03` / `confirmation_ref: E1`; L3 keeps Q-S1 and gains
  `confirmed_on: 2026-12-03`. No other line changed (check: `git show 66afb9c`).
- `eta-rxncat case check tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml`: exit 0, before
  the commit and again after the runs.
- E2, "A: Confirmed" (no case.yaml field): xyz sha256 A-1
  `2efcbf9e957c665dbe08cea5b7cf7b87584ea3db206f3ff3027127291515c507`, TS-1-major
  `6966584a6cb7cbf373095738d8ba710aebcd12bf2253df35c002ab9e5216996c`, TS-1-minor
  `23cdfc2ab58b579bc6170e2aca7fe66b635c4a5e766b71a16c2e1642fc339f21`, B-1
  `2c78935a066d184936f9164321fefc5d2725aaa88ec4ab5a42133c59024323c2`; both TSs active atoms
  [0, 1, 2, 5, 7, 10, 13, 31], forming bond [5, 10], breaking bond [0, 1] (SI order, 0-based).

## Runs (requirement 1)

Both after the lead's go (slice 04 PASS), through `hacf-host.py job run --rig eta-rxncat-hacf`,
no `--gpu`, the host check first inside the slot, `ETA_RXNCAT_XTB` set.

| Job | Slot command | Host check | Result |
|---|---|---|---|
| `s06-uma`, `--ram-mb 6144` | `timeout --signal=ABRT --kill-after=30 1019 uv run --no-sync pytest tests/e2e/test_case_studies.py -m e2e -k cpa-aza-cope-falcone2021 -v -rs -p no:cacheprovider --basetemp=<S>/uma-basetemp --junitxml=<S>/uma-junit.xml`, `ETA_RXNCAT_ACCEPTANCE=1`, `PYTHONFAULTHANDLER=1` | MemAvailable 19143 MB (floor 8192), ok; desktop GPU clients recorded | job exit 0; 1 passed, 0 skipped; 07:41:28Z to 07:49:47Z; 498.0 s; max RSS 5436024 kB |
| `s06-gfn2`, `--ram-mb 4096` | `systemd-run --user --scope -p MemoryMax=3G -p MemorySwapMax=0` over a driver: `eta-rxncat run plans/gfn2.plan.yaml` (timeout 5400), `summary` (600), `case compare` with BOTH summaries (600) | MemAvailable 19269 MB (floor 6144), ok; one small foreign pytest recorded | job exit 0; walls 574.2 / 0.2 / 0.3 s, each exit 0; max RSS 540024 kB |

Timeouts: UMA 2 × (55.7 + 153.0 + 55.5 + 245.4) = 1019 s. GFN2 2 × (155.4 + 1651.8 + 1652.6 +
1679.5 + 1653.3 + 154.7) = 13895 s, held at the 5400 s ceiling. TS-1-minor has no GFN2
measurement. Peak GPU memory was not sampled.

Outcomes: K1 27.27 pass, K2 −6.38 pass (both UMA TSs pass identity). GFN2: A-1 and B-1 computed;
both TS nodes `all_templates_failed` / `seed:ts_search_failed:no_reaction_mode`.

## Candidates, bundle, CSP (requirement 2)

- `git show --stat 8ad7883`: 29 files, 2480 insertions, every path under
  `tests/candidate_outputs/v0.10.1/` (`<case>.uma/`, `<case>.gfn2/`, `review/`). Not read after
  the commit; nothing promoted.
- The one edit to an output: `junit.xml`'s `hostname` attribute is `<host>` (publish rule).
- Bundle: built by the tutorial's block 5 (UMA comparison only). `sha256sum -c MANIFEST.sha256` on
  the scratch bundle exit 0 (7 files); the recorder re-verified the copied tree against it.
- Browser check (throwaway Playwright, Chrome 158 and Firefox 159, `file://`, no `bypass_csp`):
  0 CSP violations, 0 console errors, 0 dialogs, 0 remote requests in both; case page present with
  11 rows and 36 resolving links; the one candidate mounts its panels. Control: a remote image is
  blocked and counted in both. It checks no animation or playback.

## Record and refusal tests (requirement 3)

- `acceptance_record_case.py --case cpa-aza-cope-falcone2021 --version 0.10.1
  tests/candidate_outputs/v0.10.1 docs/prd/v0.10.1/ACCEPTANCE_RESULT.json`: exit 0,
  `stall_count 0`.
- `tests/unit/test_acceptance_record_case.py`: 27 tests (a complete tree, 25 refusals each writing
  nothing, the command), on a tree made by the tutorial's blocks on the fake engine.

## Phase 3 body (requirement 4)

`<home>/.cache/eta-rxncat-tmp/phase3-v0101-body.md` (comparison table, windows with T11's
arithmetic, K2 caveat, Q-V1, TS validation, E2, topology, GFN2, ALPB ΔΔG‡, walls and memory).

## Checks

- Full suites on `6fe965d` plus the working-tree ledger flags, each `hacf-host.py job run --rig
  eta-rxncat-hacf --ram-mb 4096`, in-slot host check ok:
  - extras fork (numpy 2.4.6), job `exec1016-extras`: `uv run --no-sync pytest -q -p
    no:cacheprovider`: 4560 passed, 1 skipped, 249 deselected, exit 0.
  - no-extras fork (numpy 2.5.5, scratch venv, removed), job `exec1016-noextras`: 4557 passed,
    4 skipped, 249 deselected, exit 0.
- `ruff check .` 0; `ruff format --check . --extend-exclude spec/archive --extend-exclude
  spec/process` 0; `mypy` 0 (109 files); `python3 tools/publish_scrub.py` 0 (3432 files).

## Ledger

- `hyper_codegraph.py index`: `index: ok` (Task 1 and again before the updater).
- `ensure-node --from-spec`: exit 0; skipped the three globs and the three e2e paths (owned by
  `eta_rxncat_species_runner`); appended `spec/compiled/architecture.yml` to
  `eta_rxncat_integration`.
- `ensure-node --id eta_rxncat_integration --files 'tests/integration/**'`: exit 0; the ledger is
  then byte-equal to before both calls.
- `hypergraph_updater.py --from-diff d7cc14d --apply --slice OPR.0.10.1.6 --json`: exit 0, once.
  Dirty: casestudy, scaffold, species_runner. Radius adds cli, integration, reporting, review,
  scheduler, selectivity. `lore_stale_candidates`: none. Unmapped of this slice:
  `tests/unit/test_acceptance_record_case.py` (mission files, candidates, backups and `spec/` paths
  also listed).
- It ran while slice 05 was in audit, which moves flags on shared nodes. Not hand-edited.

## For the auditor to rule on

1. Task 1's commit made `test_cpa_case.py`'s "only L3 is confirmed" test false between `66afb9c`
   and `bad362c` (the spec commits `case.yaml` alone); `bad362c` replaces it.
2. The GFN2 step's `case compare` reads both summaries (lead ruling 07:37Z): alone, the gated UMA
   rows K1 and K2 would fail as `plan_run_missing`.
3. The recorder's bundle check allows 5e-4 kcal/mol between the run data's values and the
   comparison's: the run data rounds to three decimals.
4. The recorder reads `tutorial_blocks.json` as the tutorial plan's walls and `walls.json` as a
   harness plan's.
5. Topology: the run records hold audits for A-1 and B-1 only, none for either TS; the Phase 3 body
   says so, against the SPEC's "topology records for the four structures".
6. GFN2 TSs end `no_reaction_mode`, not the `wall_time_exceeded` of the pre-build runs; recorded as
   it is (T10 names `ts_search_failed:*`). Not investigated.
7. The K2 caveat: "UMA sits 2–4 kcal/mol above DFT" holds for the pre-build values at the SI
   geometries (2.1 to 3.3); this run sits 4.6 to 6.0 above. The body gives both.
8. `SOURCES.md:67` still says the values are unconfirmed: outside this slice's touches; lead ruling
   07:37Z: slice 07 takes it.
9. Seen on the case page, slice 05's code: the licence line reads "… and the cited printed values in
   case.yaml and the cited printed values" (tutorial block 5 appends a phrase the `committed` list
   already holds). Not changed; the bundle shows it.
