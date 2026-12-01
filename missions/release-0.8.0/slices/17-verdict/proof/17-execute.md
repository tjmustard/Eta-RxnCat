---
slice: OPR.0.8.0.17
candidate_sha: 9f81293
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy exit 0;
  default pytest 3873 passed; Tier X 6 passed; E2E acceptance 0 skips; verdict
  generated"
---

# Execute proof: OPR.0.8.0.17 verdict, README, CHANGELOG and the 0.8.0 bump

Builder record, not a QA verdict. `Start` is `dc3e40e` (TJ's promotion commit). Commits: C1 `1e9b54e`
(version, README, CHANGELOG, DV marks, verdict generator, export fix, design export), fix `2e555b5`
(graph-file scan), C2 `9f81293` (the generated verdict). The ledger flags, progress rows and this
proof follow as the closing commit. Worktree `<home>/.cache/eta-rxncat-tmp/wt-v080`, branch
`feature/eta-rxncat-v0.8.0`. No push, no tag. Every ΔG, ΔG‡ and ΔΔG‡ quoted is quasi-RRHO: Grimme,
Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497.

## Environment

The main checkout's interpreter with the worktree's source first
(`PYTHONPATH=<worktree>/src`, cwd the worktree; no `uv run`, no `.venv` in the worktree).
`python -c "import eta_rxncat; print(eta_rxncat.__file__)"` printed
`<home>/.cache/eta-rxncat-tmp/wt-v080/src/eta_rxncat/__init__.py`. `test_package.py::test_version`
passed at 0.8.0, so the editable-install metadata caused no failure. `TMPDIR` on disk;
`ETA_RXNCAT_XTB` set.

## Verdict runs (evidence directory `verdict-080`, run sha `2e555b5`)

| Run | Exit | Seen |
|---|---|---|
| `ruff check .` | 0 | All checks passed |
| `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1057 files already formatted |
| `mypy` | 0 | no issues in 102 source files |
| `pytest` (default) | 0 | 3873 passed, 4 skipped, 226 deselected, 606 s |
| Tier X `-m "integration and xtb" tests/integration`, `ETA_RXNCAT_ACCEPTANCE=1` | 0 | 6 passed, 0 skipped, 100 deselected |
| E2E skip check `pytest tests/e2e`, `ETA_RXNCAT_ACCEPTANCE=1` | 0 | 618 passed, 0 skipped, 108 deselected |

The first default run, at `1e9b54e`, exited 1: `test_every_existing_graph_file_still_loads` loaded
the promoted `tests/fixtures/v0.8.0/*/scheduler_run.json` as a graph (it carries `schema_version`
and `nodes`). The fix skips a file with `plan_sha256`; the fixtures are untouched. All runs above
are at the fixed commit. The 4 default skips are `test_engine_keying` fairchem tests ("fairchem is
not installed" in the main env); the default suite's skips are reported, not gated.
`python3 tests/e2e/acceptance_record_v080.py verdict <record> <evidence>` wrote the `verdict` key
(exit 0); its refusals are tested (`test_verdict_refuses_and_writes_nothing`).
The host check was blocking and separate before each heavy command; HACF's lead was told
"starting" and "done".

## Other checks

`python3 tools/publish_scrub.py` exit 0 (2628 tracked files, 0 violations) before each commit, no
baseline change. `tests/unit/test_identity.py`, `test_references.py`, `test_package.py`,
`test_doc_refs.py` and `test_publish_scrub.py`: 345 passed. `git show --name-only dc3e40e` lists
only `tests/fixtures/v0.8.0/` paths (candidates-only). Ledger: `ensure-node --from-spec` exit 0, node
`eta_rxncat_scaffold` files 35 to 37, none dropped, the generator skipped as owned by
`eta_rxncat_species_runner`; description 1697 characters. `hypergraph_updater.py --from-diff dc3e40e
--apply` once, exit 0.

## Judgments

- **d818e4c** (`test_references.py` accepts a linked arXiv id, a URL with a version or date, a DOI
  or `(to check)`). Sound: each form has a positive and a negative test, and a bare `arXiv` word or
  a URL without a version fails. Weakness: the date test accepts any four-digit year in the entry,
  so a URL entry with an unrelated year passes. Acceptable; no change.
- **README line 110** said the GPU Hessian class does not include `cartesian_basis`. Wrong against
  ADR-0072 and `gpu.py` (`HessianClass` has `cartesian_basis`; one Cartesian class). Fixed.

## Deviations for the auditor

1. Files outside the slice's touches, each needed: `tools/publish_scrub.py` and
   `tests/unit/test_publish_scrub.py` (the lead's N1 exporter fix and its test; one existing
   expectation changed to the wrapped form), `tests/unit/test_package.py` (version string),
   `tests/e2e/test_acceptance_record_v080.py` (verdict tests), `tests/unit/core/test_graph_pathway.py`
   (the scan fix above), `docs/prd/v0.8.0/design/*` (the design export).
2. "E2E suite skip check" is read as `pytest tests/e2e` under `ETA_RXNCAT_ACCEPTANCE=1` (the
   unmarked E2E-directory tests); the marked heavy E2Es are the promoted slice 14 to 16 runs.
3. The `(to check)` marks in `tests/unit/orchestrator/data/energetic_span/` (`SOURCES.md` and three
   JSON `temperature_note` fields) are outside the touches and left as they are; README References
   has none open. TJ confirmed both temperatures (Phase 3 A7). The lead may want a follow-up.
4. DISCREPANCIES rows were marked `resolved (slice N)` as the slice asks; the audit's PASS lists
   for those slices were not re-read.
5. Design export: both source sha256 values match the drafts README; the export passed the gate.
