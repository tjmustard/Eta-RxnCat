---
slice: OPR.0.10.3.5
candidate_sha: 55cb08a
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: H check 8/8 pass; suites 5297/1 and
  5294/4 at 55cb08a; scrub 0; ADR-0094 still PROPOSED; no engine run"
---

# Slice 05 builder evidence (not a QA verdict)

Start `2a52d3c`. Release commit `55cb08a`; the verdict, proof and ledger are the commit after it.
`<scratch>` is the builder's scratch directory under `<home>`. No engine ran. No file under `src/`
changed except the version string. Every ΔG, ΔG‡ and ΔΔG‡ is quasi-RRHO: Grimme, Chem. Eur. J.
2012, 18, 9955, DOI 10.1002/chem.201200497. Case: DOI 10.1021/acs.jpca.1c09336.

## 1. Versions, record counts, CHANGELOG (requirement 1)

- `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock`: 0.10.2 → 0.10.3; `test_package.py` pin
  and docstring the same. `uv lock --check` exit 0.
- `test_dump_stability.py` `COUNTS`: `run_data.json` 26 → 27, `scheduler_run.json` 80 → 82,
  `summary.json` 22 → 24; `plan.json` 74 unchanged. No other value changed.
- CHANGELOG `[0.10.3]`: slices 01 and 02's `[Unreleased]` lines are kept word for word. It holds the
  one-conformer quotes, the K rows (K1 +5.35 / 12.59, K5 +2.42 / 10.78, K2 15.92 / 18.94, K3 21.26,
  K4 4.80, K6 17.12, K1g none), expected against actual (GFN2 TSs `missing`: `max_steps`,
  `mode_lost`; GFN2 N-H to Ru; TS_cis's three Ru contacts; margins 0.070/0.067 and 0.169/0.144; σ
  provisional), node E, G-E and the metal bond rule deferred, Phase 3, the H check, the v0.10.2
  override, and that the release waits on ADR-0094.

## 2. Offline hydrogen check (TJ Q-S1)

`.venv/bin/python <scratch>/hcheck.py`: exit 0, **8 checks, all pass**. eta's `perceive_bonds` on
each shipped geometry against its SI input `xyz/<id>.xyz`. Pass = the set of bonds with an H in
them is the same set (none lost, none new, so no H moved).

| Shipped geometry (under `tests/fixtures/v0.10.3/`) | X-H bonds in / out | Lost / new X-H | New heavy-heavy bonds |
|---|---|---|---|
| `...uma/ts_review/TS_trans.t1.uma.m0.xyz` (`67ae045a1824fd0c`) | 50 / 50 | none | none |
| `...uma/ts_review/TS_cis.t1.uma.m0.xyz` (`f67eacfa09741cfe`) | 50 / 50 | none | Ru0-N25, Ru0-C33, Ru0-C40 |
| `...uma/ts_review/TS_trans.t1.gfn2_alpb_toluene.m0.xyz` (`d8d9e27fb3797145`) | 50 / 50 | none | none |
| `...uma/ts_review/TS_cis.t1.gfn2_alpb_toluene.m0.xyz` (`0d0e47be110ac568`) | 50 / 50 | none | Ru0-N25, Ru0-C33, Ru0-C40 |
| `review/run_data.json` int4atrans, optimisation last frame | 50 / 50 | none | none |
| `review/run_data.json` int4atrans, frequency geometry | 50 / 50 | none | none |
| `review/run_data.json` TS_cis, frequency geometry | 50 / 50 | none | Ru0-N25, Ru0-C33, Ru0-C40 |
| `review/run_data.json` TS_trans, frequency geometry | 50 / 50 | none | none |

- `run_data.json` sha256 `b3aba1b222862f2e…`, equal to the acceptance record's input for it.
- The int4atrans optimisation's first frame equals the SI file (max |dx| 0.0). The TS frequency
  geometries equal the `ts_review` UMA files within 5e-6 Å.
- No metal-heavy bond is lost on any of them. New contacts are recorded, not gated (TJ Q-S2).
- Not checked: the GFN2 search outputs (failed, not shipped as results).

## 3. Roadmap and References (requirement 2)

README diff `2a52d3c..55cb08a`, Roadmap (lines abbreviated; `git diff 2a52d3c 55cb08a -- README.md`
gives them whole):

```
+ Built: - **v0.10.3**: the third catalyst-family case and the first metal one, ... one conformer per
         structure: Martínez ... *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI 10.1021/acs.jpca.1c09336.
  Planned lead sentence: "v0.10.4 and v0.10.5 are releases of their own, ..."
- v0.10.3: Ru: Peschek 2019; Martínez 2022
- v0.10.4: charged-species support
+ v0.10.4: structure identity and conformer ensembles (no citation)
+ v0.10.5: charged-species support
- v0.10.5 Ir      + v0.10.6 Ir
- v0.10.6 Pd      + v0.10.7 Pd
- v0.10.7 NHC (Yu), "after v0.10.4 lands charged species"
+ v0.10.8 NHC (Yu), "after v0.10.5 lands charged species"
- v0.10.8 Ni      + v0.10.9 Ni
- v0.10.9 Rh      + v0.10.10 Rh
```

- Citation source: `python3 <scratch>/citecheck.py`: the Martínez citation on the Built line is
  byte-identical to the Planned line, README line 739 at `cbd0671` and at `5f71c28` (both True).
  Peschek is not on the Built line (slice SPEC); it stays in `### References`.
- Every kept Planned line's citations are unchanged; only version labels moved.
- References diff: none in this slice (slice 03 added the entries).
- Also in README: pitch bullet, release badge, the "What is" paragraph, "Case studies (v0.10.3)"
  with the one-conformer quotes.

## 4. DISCREPANCIES, SOURCES, tutorial

- `docs/prd/v0.10.3/DISCREPANCIES.md`: new, DV-01 to DV-11.
- `SOURCES.md`: the stale "unconfirmed" sentence replaced; a one-conformer section added.
- `case.yaml`: **not changed**. A comment edit would leave the case dump pin as it is but move the
  file's sha256 (`6419a17a…`), which `ACCEPTANCE_RESULT.json` and both promoted
  `case_comparison.json` record.
- Tutorial: one-conformer limit with the quotes, TS_cis's contacts, the release's values, the GFN2
  actuals. Its command blocks are unchanged.

## 5. Design export (requirement 4)

```
python3 tools/publish_scrub.py export spec/archive/20261205_022204_release_0_10_3/Draft_PRD.md docs/prd/v0.10.3/design/Draft_PRD.md          exit 0 (home_path 1)
python3 tools/publish_scrub.py export spec/archive/20261205_022204_release_0_10_3/RedTeam_Report.md docs/prd/v0.10.3/design/RedTeam_Report.md  exit 0
```

Sweep counts: `\.pdf\b` 2, `\.zip\b` 3, `_si_` 3, `.xyz` names 4. Every `.pdf`, `.zip` and `_si_`
hit is the documents' own text of the sweep pattern (Draft lines 601 and 731, report line 174). The
`.xyz` names are repo paths (Draft 535, report 59) and two scratch input names of the planning runs
(Draft 612 `4atrans.xyz`, 617 `continuation_seed.xyz`), none an SI or PDF file name. SI and PDF
file names: 0; replacements: 0. The archive was read through the export tool only.
`test_references.py` green after the export (527 passed with dump stability, package and
`tests/unit/casestudy`). `python3 tools/publish_scrub.py` exit 0.

## 6. Lore (requirement 5)

`python3 .agents/scripts/hyper_lore.py list --json`: ADR-0093 `PROPOSED`, ADR-0094 `PROPOSED`.
**The slice stops at "ready, waiting on TJ's lore approval of ADR-0094".** Nothing approved.

## 7. Oracle and suites on `55cb08a`

Each through `hacf-host.py job run --job <job> --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c
'<cpu hostcheck> || exit 3; cd <repo> && <command>'`; the check excludes the 14 `cooperating_pids`
that `job status --json` listed (full list in `<scratch>/suite-*.log`).

| Job | Command | job exit | Result |
|---|---|---|---|
| `v0103-s05-suite` (ended 22:04:23Z; MemAvailable 15956 MB) | ruff check; ruff format --check (excluding spec/archive, spec/process); mypy; publish scrub; uv lock --check; `uv run --no-sync pytest -q -p no:cacheprovider -rs` (numpy 2.4.6) | 0 | all clean (1413 files formatted, 112 typed, scrub 0 of 4514); 5297 passed, 1 skipped, 257 deselected |
| `v0103-s05-suite-none` (ended 22:26:18Z; MemAvailable 15137 MB) | `<scratch>/venv-none/bin/python -m pytest -q -p no:cacheprovider -rs` (numpy 2.5.5) | 0 | 5294 passed, 4 skipped, 257 deselected |

No submit returned 75 or 3; the second job waited 11 min in the line. Skips: the console-script
smoke (torch installed); four fairchem `test_engine_keying` tests without extras. E2E skips from
slice 04's record: `engines.uma.junit` 1 test, 0 skips.

## 8. For the auditor to rule on

1. **Roadmap renumbered** against the slice's "renumber nothing" and R20 gate 2: the lead's brief,
   under TJ's "renumber or shift as you need".
2. `case.yaml`'s header comment left stale (section 4), against the lead's declared addition.
3. The citation was checked against both `cbd0671` (SPEC) and `5f71c28` (brief): identical.
4. Stale numbers outside the touches, not changed: `docs/case-studies/POLICY.md` "v0.10.2 to
   v0.10.6"; ADR-0094 says Pd is built in v0.10.6.
5. The CHANGELOG says "A metal bond rule is not part of this release (v0.10.4)".
6. The mission NOTES `[deviation]` line for slice 03's PM1-only sign basis was already there
   (recorded at slice 04); not duplicated.
7. Two commits, not one: the suites ran on `55cb08a`, then the verdict, proof and ledger.
8. One command of mine was refused by the lore gate hook: it ran `hyper_lore.py list` together with
   an inline Python heredoc. The plain `list` was then run on its own. No gated verb was attempted.
