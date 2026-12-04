---
slice: OPR.0.10.0.12
candidate_sha: da096bd465536563db772d39b6727dae7ef82836
artifact_type: guard
verdict: CLEAR
money_evidence: "operator commit da096bd: 30 added blobs equal the staged files;
  ACCEPTANCE_RESULT.json regenerated, equal to the preview; 32 tests, scrub 0"
---

# Execute proof 2: OPR.0.10.0.12 operator's candidates commit and the regenerated record

Builder record, not a QA verdict. Closes the open items of `01-execute.md`. Offline. No push. `<run>`
is the seat's scratch directory of this slice.

## 1. The operator's candidates commit, verified by blob id (requirement 6)

Commit `da096bd465536563db772d39b6727dae7ef82836`, parent `0220d51`, local only.
`<run>/verify.py da096bd...`: exit 0. `git diff-tree` shows exactly 30 added files, the same path set
as `<run>/MANIFEST.sha256` (under `crest_t5.uma/`, `crest_cu_ts.uma/`, `crest_loose_pucker.uma/` of the
v0.10.0 candidate directory). Each new blob id equals `git hash-object` of the builder's staged file
under `<run>/final/`, and each staged file's sha256 equals its MANIFEST line. No candidate path was
read by the seat. `git show --stat da096bd` was not run as written: the same listing comes from
`diff-tree`. The operator reported `sha256sum -c` exit 0 and the publish scrub exit 0. Its model
footer line names the operator's model, not the one in the staged message.

## 2. Acceptance record (requirement 6)

`uv run --no-sync python tests/e2e/acceptance_record_v0100.py <run>/accroot
docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`: exit 0. `cmp` with `<run>/ACCEPTANCE_preview.json`: exit 0.
sha256 `3e7a37be816203b9cb5b587ac3e35d3113fb6f53df9a2b9e5e7ddfa35ef79f62`. Commit `e351aa1`: 2003
insertions, no deletion; the rows `crest_t5_uma`, `crest_cu_ts_uma`,
`crest_loose_pucker_diagnostic` and their 10 `inputs` entries.

## 3. Checks after regeneration

`uv run --no-sync pytest -p no:cacheprovider -q tests/e2e/test_acceptance_record_v0100.py
tests/unit/test_references.py`: exit 0, 32 passed. `python3 tools/publish_scrub.py`: exit 0, 3752
files, 0 violations. No file under `src/` or `tests/` changed since `4a42940` except the operator's
candidates, so the full suites of `01-execute.md` section 7 were not run again.

## 4. Ledger

- `hyper_ledger.py ensure-node --from-spec`: exit 2, the slice has no `node_id`; nothing changed.
- `hyper_codegraph.py index`: exit 0.
- `hypergraph_updater.py --from-diff bcd388b --apply --slice OPR.0.10.0.12 --json`: exit 0, run once.
  Marked dirty: `eta_rxncat_cli`, `core`, `hw_probe`, `scaffold`, `selectivity`, `species_runner`,
  `store` (each with the `eta_rxncat_` prefix).

**For the auditor:** this slice changed no file under `src/`. Matching the range's file names against
the nodes' `files` globs, `cli`, `hw_probe` and `store` match only because
`spec/compiled/architecture.yml` changed in the range (slice 11's close-out `25fc5ce`); `core` matches
that and `tests/unit/test_dump_stability.py`. `species_runner` and `selectivity` match this slice's
test files; `scaffold` matches README and the record.
