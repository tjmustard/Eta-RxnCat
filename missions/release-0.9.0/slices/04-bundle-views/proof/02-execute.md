---
slice: OPR.0.9.0.4
candidate_sha: 047878923959f
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: fix round 1; full pytest 4084 passed 4
  skipped; ruff, format oracle, mypy, publish_scrub clean; key-join tests fail
  on the start commit"
---


# Slice 04 fix round 1: builder evidence (not a QA verdict)

Start `ebed62f`. Fixes audit FAIL U1 (key join) and U2 (product mode rows), mission T15.
Environment: `TMPDIR=<home>/.cache/eta-rxncat-tmp`, `ETA_RXNCAT_XTB` set.

## What changed

- `orchestrator/species.py`: `SpeciesResult.frequency_keys` (kept records' `source_ids` to the
  runner's `freq_key`), additive and in memory; no result, key or record of the runner changes.
- `core/run_plan_models.py`: `ConformerMemberRecord.frequency_key` (default empty, left out of the
  serialised form when empty). `orchestrator/scheduler.py` copies it per member.
- `review/export.py`: the lowest member of each (species, level) set names its frequency row by id,
  chosen by that key; the export holds that row in the existing `frequencies` list whether or not a
  transition state lists the species as an endpoint (products included).
- `review/bundle.py`: the mode table reads the row the set names; no order or position join. A
  record without weights keeps the old first-kept-row path, labelled "weights not recorded".

## Deviation for the auditor to rule on

RunData's `ConformerMember` had no field through which the bundle could learn the key, and the
contract names none. I added optional `frequency_id` (a reference into the existing `frequencies`
list, set only on the lowest member, `None` otherwise) to `review/run_data.py`, and regenerated
`run_data.v1.schema.json`. `SCHEMA_VERSION` stays 1; no new list. Old documents read unchanged.

## Requirement 6

- Key equals the runner's: `test_scheduler_conformers.py::test_each_member_carries_the_runners_frequency_key`
  (spy on `run_species`, two levels; each key is a `kept` row of the same unit).
- `lowest_index != 0`: `test_views_v090.py::test_the_mode_row_is_chosen_by_the_lowest_members_key_not_by_order`.
- Two levels: `::test_a_two_level_run_has_one_row_per_species_and_level`.
- Product species: `::test_a_product_species_gets_its_lowest_members_row` (not an endpoint of any candidate).
- Neutrality: `::test_frequency_key_is_outside_the_digest_and_the_projection` (projection byte-equal
  with and without the key; empty key omitted; round-trips byte-equal);
  `::test_the_export_bytes_of_a_record_without_the_key_are_unchanged`; the pinned plan digests
  (`test_plan_compat_v090.py`) are in the full suite.
- The three key-join view tests fail on `ebed62f` (checked in a throwaway worktree, removed).

Bundle excerpt (two-level fake-engine run), species headings of the mode table:

    Dn, low, minimum (lowest member; 0 imaginary)      Dn, mid, minimum (lowest member; 0 imaginary)
    Dx, low, minimum (lowest member; 0 imaginary)      Dx, mid, minimum (lowest member; 0 imaginary)
    R, low, minimum (lowest member; 0 imaginary)       R, mid, minimum (lowest member; 0 imaginary)

Dn and Dx are products.

## Commands and exits

| Command | Exit |
|---|---|
| `python3 .agents/scripts/hyper_codegraph.py index` | 0 (`index: ok`) |
| targeted `pytest` (views + scheduler conformers) | 0 (45 passed) |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (1119 files) |
| `uv run mypy` | 0 (104 files) |
| `python3 tools/publish_scrub.py` | 0 (0 violations) |
| `hacf-host.py job run --job exec090-04fix-fullsuite --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && uv run pytest -q'` | 126: my setup slip (host-check script not executable); no test ran |
| same, `--job exec090-04fix-fullsuite2`, `bash <hostcheck>` | 0: 4084 passed, 4 skipped, 226 deselected (host check passed in the slot) |
| `hyper_ledger.py ensure-node --from-spec <SPEC>` | 0 (no change; globs and other nodes' files skipped) |

## Not done

- The headless Chrome CSP render check was not re-run this round. CSP and JS are unchanged
  (`test_the_csp_and_the_scripts_are_unchanged`, `test_eta_view_js_is_unchanged`): `unknown` for a
  browser re-check of the changed bundle; slice 06 repeats it on the real bundle.
