---
slice: OPR.0.9.0.4
candidate_sha: c099318
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 4039 passed 4 skipped; ruff,
  format oracle, mypy, publish_scrub exit 0; headless Chrome 0 CSP violations
  (control 1)"
---

# Slice 04 builder evidence (not a QA verdict)

Start `1c83ba5` (v0.9.0 branch, after resolve's replan `e43705d`). Code commit `c099318`.
Environment: `TMPDIR=<home>/.cache/eta-rxncat-tmp`, `ETA_RXNCAT_XTB` set; framework scripts run
with `python3`.

## 1. What was built

- `core/run_plan_models.py`: `ConformerMemberRecord`, `DroppedConformerRecord`,
  `SpeciesConformerRecord`, `species_conformer_order`, `SchedulerRun.species_conformers` (omitted
  when empty via `_omit_empty_review_lists`; unique and ordered by the species-unit key).
- `orchestrator/scheduler.py`: `add_species_unit` appends one record per unit that returned a
  `SpeciesResult`, from that result (`_conformer_record`); `species.py` is untouched; the list is
  outside `result_projection`.
- `review/run_data.py`: optional `topology: list[TopologyEntry]` and `conformers:
  list[ConformerSet]`, `SCHEMA_VERSION` stays 1 (`CHANGES` gains a v0.9.0 line); the committed JSON
  Schema was regenerated with `python3 -m eta_rxncat.review.schema`.
- `review/export.py`: `_topology` and `_conformers` fill the sections in `export_scheduler_run`,
  conformers only from `species_conformers`; a run without it gives sets with
  `weights_recorded_bool: false` from the frequency dispositions.
- `review/bundle.py`: Python-built topology, conformer and frequency mode tables.

## 2. Proof contract

1. **Reader compatibility** (requirement 1): `test_views_v090.py::test_a_committed_v080_document_reads_unchanged`
   (every `tests/fixtures/v0.8.0/*/run_data.json`: reads, no new section, canonical bytes equal) and
   `::test_the_committed_v070_stub_reads_unchanged`.
2. **Tables** (requirement 2): `::test_the_three_tables_render_from_a_fake_engine_run`,
   `::test_the_mode_table_lists_only_the_chosen_rows_and_has_no_plot`. Bundle of the toy run: 10
   tables; headings `Topology`, `Intact structures`, `Conformers`, `Frequency modes`; mode headings
   name "minimum (lowest member)" and "transition state (lowest-G member)".
3. **CSP and JS** (requirement 3): `CONTENT_SECURITY_POLICY` not in the diff;
   `::test_the_csp_and_the_scripts_are_unchanged`; `::test_eta_view_js_is_unchanged` (sha256 equal
   to `1c83ba5`). Render check: headless Chrome (`google-chrome --headless=new --enable-logging`,
   file://, through the host queue as `s04-render-check`, exit 0) on the fake-engine bundle:
   0 CSP violation lines; the negative control (a remote image under the same CSP): 1. This is
   the bundle's own render path; slice 06 repeats the browser check on the real bundle.
4. **Budget** (requirement 4): the two sections add 3,282 bytes (31,227 vs 27,945) to the toy
   run's document (7 topology entries, 3 conformer sets). The largest committed v0.8.0 document is
   864,585 bytes (`t4_unmapped.uma`); the bundle holds the document twice, so the sections would
   have to grow far past the test bound (200 kB each) to threaten the 25 MB limit.
   `::test_the_new_sections_stay_inside_the_bundle_budget`. The v0.8.0 fixtures carry no stored
   store rows here, so `ExportBudgetError` on a committed record was not re-exercised: `unknown`.
5. **`species_conformers`** (requirement 5): `test_scheduler_conformers.py` (keys equal the
   species units; weights, temperature, lowest index, energies and drops equal the runner's
   `SpeciesResult` captured by a spy; `g_rel` = (G - G_lowest) x 627.5094740631; outside the
   projection; absent key round-trips byte-equal), `test_plan_compat_v090.py` (pinned projection
   digests still equal), and `test_views_v090.py::test_a_committed_v080_fixture_renders_weights_not_recorded`.

## 3. Commands and exits

| Command | Exit |
|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 (`index: ok`) |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1112 files) |
| `uv run mypy` | 0 (104 files) |
| `python3 tools/publish_scrub.py` | 0 (0 violations) |
| `hacf-host.py job run --job exec090-04-fullsuite --rig eta-rxncat-hacf --ram-mb 4096 -- bash <wrapper>` (host check passed in the slot; then `uv run pytest -q`) | 0: 4039 passed, 4 skipped, 226 deselected |
| `hacf-host.py job run --job s04-render-check --rig eta-rxncat-hacf --ram-mb 2048 -- bash <script>` | 0 |
| `hyper_ledger.py ensure-node --from-spec <SPEC>` | 0 (no change; globs and other nodes' files skipped) |
| `hypergraph_updater.py --from-diff 1c83ba5 --apply --slice OPR.0.9.0.4 --json` | 0 |

## 4. Ledger

`eta_rxncat_review` files before and after `ensure-node`: unchanged (the six entries). Marked dirty:
cli, core, hw_probe, review, scaffold, scheduler, species_runner, store; their radius needs_review.
Lore stale mark written by the hook: ADR-0077.
