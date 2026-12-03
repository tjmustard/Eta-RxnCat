---
id: OPR.0.10.1.5
slice: 05-tutorial-case-page
mission: release-0.10.1
status: active
stage: wip
verified: "2026-12-03 against scaffold (hyper_scope slice create)"
created: "2026-12-03"
intent: "Write the CPA 2-aza-Cope tutorial, the tutorial runner and one parametrized case E2E over every case directory, and add the optional RunData case section and a Python-rendered case-study section in the review bundle, proven offline."
depends_on: [OPR.0.10.1.2, OPR.0.10.1.4]
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_review
parent: null
hacf_touches: [docs/tutorials/cpa-aza-cope.md, tests/e2e/tutorial_runner.py, tests/e2e/test_case_studies.py, src/eta_rxncat/review/run_data.py, src/eta_rxncat/review/export.py, src/eta_rxncat/review/bundle.py, src/eta_rxncat/review/schema/run_data.v1.schema.json, "tests/unit/**", spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, "--no-sync", ruff, check, .], [uv, run, "--no-sync", ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, "--no-sync", mypy], [uv, run, "--no-sync", pytest], [python3, tools/publish_scrub.py]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Tutorial, tutorial runner, parametrized case E2E and the case page

## Intent

Write `docs/tutorials/cpa-aza-cope.md`, the tutorial runner and one parametrized case E2E over every
case directory, add the optional RunData `case` section and a Python-rendered "Case study" section in
the review bundle, all proven offline on a fake-engine run (mission R14–R17; G5; US-007, US-008;
carry-in H-5; red team M-1, M-2, M-6, L-2, L-3).

Context the builder needs:
- **Tutorial (R14):** sections and claims as mission R14; numbers only from `case.yaml`, the PM record
  and the mission's literature table (doc claims derived from records); M-2 wording ("at these
  structures", never "the gas-phase value"); the 21.9 vs 22.01 known-mismatch note; the window
  explained as UMA reproducibility with the literature delta beside it; PM1's UMA ΔE‡ (21.82) beside
  L9 (18.54). First block: "from a source checkout" and `export ETA_CASES=…` relative to the repo
  root (M-6). Runnable blocks fenced exactly ```` ```sh eta-run ````: `case check`, `run` on the UMA
  plan, `summary`, `case compare`, `bundle`. Cites Falcone 2021, UMA/OMol25, GFN2-xTB, ALPB (README
  References DOIs) and Grimme 2012 (L-2).
- **Runner (R15):** `tests/e2e/tutorial_runner.py` `extract_blocks(md)` / `run_blocks(blocks, cwd,
  env)` as mission R15 (refuse an unterminated fence, any other `eta-run` info string, a block that
  `cd`s outside the scratch dir).
- **E2E (R15, H-5):** `tests/e2e/test_case_studies.py`, parametrized over
  `tests/e2e/data/cases/*/case.yaml` (one id per case), engine markers from the case's tutorial plan
  (ADR-0019), `ETA_RXNCAT_ACCEPTANCE=1` makes a skip fail. Runs the case's tutorial in a scratch dir,
  then asserts `case_comparison.json`: every gated row present and `pass`, every reported row present.
  It is not run on an engine in this slice.
- **Offline tests:** `tests/unit/test_tutorial_runner.py` with a fixture tutorial and a fake-engine
  plan proves that a changed command, a non-zero exit and a gated `fail` each fail; and that the real
  tutorial's blocks extract and their `case check` block passes offline.
- **RunData (R16):** `case: CaseView | None` in `review/run_data.py` (`RunData` `:889`; optional
  sections omitted when None `:907-913`; add a `CHANGES` line), schema stays 1; update
  `review/schema/run_data.v1.schema.json`; the lenient reader (`read_run_data` `:1039-1054`) reads
  v0.7.0–v0.9.0 documents unchanged (test on committed examples). `export_scheduler_run`
  (`review/export.py:1323`) gains keyword `case_comparison: Mapping[str, Any] | None = None`; absent →
  no section. `review` never imports `casestudy` (L-3).
- **Export honours the per-TS forming window (lead scope fix 12-03, after slice 03).** The scheduler
  path of `review/export.py` builds every `RecordRun` with validation at its defaults (`:1060`), so
  `identity()` (`:436-475`, `validate_transition_state(... options=run.validation or
  TSValidationOptions())`) judges a TS accepted under slice 03's R24 window against the default
  [1.90, 2.90] Å and reads it out of window in the bundle and the case page. Set each TS
  `RecordRun.validation` to the window the run itself used for that TS: the same substitution as
  `orchestrator/ts.py:110` `with_forming_window` (only `forming_distance_min_angstrom` /
  `forming_distance_max_angstrom` replaced; an element-pair table entry still wins for its pair), read
  from the bound template's `forming_window_angstrom` (as `scheduler.py:1322`) and, for fallback
  templates, each template's own window (as `ts_fallback.py:405`). Without a window the options stay
  the defaults, so every existing export stays byte-equal (test on a committed v0.9.0 example). Correct
  the `:1060` comment. **Grafted templates** carry no window of their own; the slice 03 audit is
  ruling on which window a grafted TS is judged with. The export follows that ruling exactly (the same
  lookup the run used, never a second rule). If the ruling has not landed when this slice starts, stop
  and ask the lead.
- **Case page (R17):** a section in `_index_html` (`review/bundle.py:674`, beside `_views_section`
  `:659`), Python-rendered, escaped; links only to views that exist; "eta favours the minor TS" in words
  when the signed value is negative. CSP (`review/bundle.py:46-49`) and every JS/asset byte-equal
  (test). The viewer's default trajectory is NOT changed here (TJ C3: polish list; mission T12).
- **Seat rules (every slice; mission §5 Slice rules SR-1…SR-7 are normative):**
  - **SR-1 Publish:** `python3 tools/publish_scrub.py` exits 0 before each commit; no baseline raise
    without a lead ruling. Proofs use `<home>`/`<seat>`/`<queue-item>`/`<planning>`. Commit messages
    carry no queue ids, seat addresses or home paths. No PDF, PDF file name or SI text (a `quote` is
    the one printed line holding the number).
  - **SR-2 Heavy runs:** only in slice 06 (and resolve's PMs). `hacf-host.py job run --rig
    eta-rxncat-hacf --ram-mb <N> -- bash -c '<host check> && <command>'`; UMA `--ram-mb 6144` with an
    8 GiB `MemAvailable` floor (TJ C1); GFN2 `systemd-run --user --scope -p MemoryMax=3G -p
    MemorySwapMax=0`, 6 GiB floor; exit 75 = busy, re-submit; a cap kill or timeout is
    stop-and-report; never lower a floor or retry larger.
  - **SR-3 Candidates:** never read `spec/archive/` or `tests/candidate_outputs/`; only TJ promotes.
  - **SR-4 Lessons:** unit-suffixed keys; order-free compared lists; measured tolerances; doc claims
    derived from records; contracts exactly as mission §5 Contracts names them; `uv run --no-sync`.
  - **SR-5 Process:** `TMPDIR` on disk (never /tmp); every framework script with `python3`; Task 1
    `python3 .agents/scripts/hyper_codegraph.py index` (`index: ok`); `hypergraph_updater.py
    --from-diff <start> --apply` **once** after the commit (re-index first; a rerun needs `git restore
    spec/compiled/architecture.yml` and a disclosure); never edit `architecture.yml` by hand; ruff
    format oracle only `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude
    spec/process`; edits via Write/Edit; plain literal `rm -f`; stage named files only (never
    `tests/test_hacf_readme.py` or `docs/ROADMAP.md`); no push, tag or promote; never touch older
    missions or `PRDs/`; no new dependency; never a bare `uv sync`. Commit under this machine's git
    identity ending with exactly `Agentic-Assistant: OpenRig (Claude Code harness) · model
    <model-id>` and `Agentic-Framework: HACF v<version> (OpenRig)` (version from
    `.agents/hacf-manifest.json`); no co-author trailer; never `--no-verify`. Ledger description cap
    2000 chars (compress above 1700).
  - **SR-6 Citations:** any ΔG, ΔG‡ or ΔΔG‡ shown cites Grimme 2012, DOI 10.1002/chem.201200497;
    every paper relied on is in README `### References` and re-cited in the tutorial and E2E docs;
    verified DOIs only; `tests/unit/test_references.py` green.
  - **SR-7 Clean room:** never open, clone, fetch or search Eta_Scripts or nMAP.

## 1. The Confidence Mandate

**Score: 9/10.** The bundle and RunData patterns exist (v0.9.0 slice 04). Residual: the tutorial's
`run` block needs an engine; offline proof covers extraction, `case check` and the fake-engine path.

## Mini-requirements

1. The tutorial exists with the required sections, fences and citations.
2. The runner extracts and runs blocks; refusals tested.
3. The parametrized E2E collects one id per case and is marked by engine.
4. Offline runner tests: changed command, non-zero exit and gated fail each fail.
5. RunData `case` optional, schema 1, old documents read unchanged; `export_scheduler_run` keyword.
6. The case page renders; CSP and assets byte-equal; no JS change.
7. The export judges each TS with the forming window its run used. Offline test with a fake-engine
   plan whose TS binding sets `forming_window_angstrom` and whose saddle's forming distance lies inside
   it but below 1.90 Å: the exported `TSIdentity` has `passed_bool: true` and no forming-distance
   reason, and with the window removed the same record reads out of window. Fallback (and grafted, per
   the slice 03 ruling) templates are covered; a v0.9.0 example re-exports byte-equal.

## 3. Implementation Plan (Task List)

- [x] Index; runner + unit tests.
- [x] Tutorial; parametrized E2E (collection-only check offline).
- [x] RunData section, schema, export keyword + tests.
- [x] Export per-TS forming window (requirement 7) + tests.
- [x] Case page + render/CSP tests; required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change any JS, asset or the CSP; no viewer default-trajectory change.
- **DO NOT** run an engine (the heavy run is slice 06).
- **DO NOT** import `casestudy` from `review`.
- **DO NOT** write a number in the tutorial that no record holds.

## Proof contract

- [ ] Runner tests and refusals (requirements 2, 4).
- [ ] The tutorial path, its fenced block list and the citations check (requirement 1).
- [ ] E2E collection output (requirement 3).
- [ ] RunData compatibility tests and the case page render with CSP/asset equality (requirements 5–6).
- [ ] The forming-window export tests (in window with it, out without it; fallback/grafted), the
  byte-equal v0.9.0 re-export, and which grafted ruling was applied (requirement 7).

## Source material

- Mission §5 R14–R17, Contracts (RunData `case`, tutorial fence); `review/{run_data,export,bundle}.py`,
  `review/schema/run_data.v1.schema.json`, `tests/e2e/data/cases/cpa-aza-cope-falcone2021/`.

## Intent visual

The case page: a "Case study" table (quantity, eta value, literature value, class, locator, gate,
verdict) under the run index, with citations and licence facts beneath it.

## Status

- compiled

## Dependencies

- OPR.0.10.1.2 (harness), OPR.0.10.1.4 (case data).
