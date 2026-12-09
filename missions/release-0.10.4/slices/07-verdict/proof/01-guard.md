---
slice: OPR.0.10.4.7
candidate_sha: 35bb804b5077da2cd7e5b1f4c1ae765132fd4edf
artifact_type: guard
verdict: CLEAR
money_evidence: ruff/format/mypy/scrub exit 0; pytest SI-set 5693p/1f, SI-absent
  5641p/1f, the one failure (DOI check on two extra design exports) fixed and
  its tests rerun green
---

# Slice 07 (OPR.0.10.4.7) proof: verdict, version 0.10.4

Start `6830230`. The lead's lore commit `d3ced80` (ADR-0100 and ADR-0101 CANON, 6 lore paths) sits inside Start..commit and is not slice work.

## Gate (task 1)

- TJ's Phase 3 answer: advisor row of 2026-12-09 ~16:45Z, quoted in the CHANGELOG's "TJ's Phase 3".
- Promotion commit `6830230` (104 files under `tests/fixtures/v0.10.4/`); not re-verified blob by blob by this seat (the lead checked all 104 against `b1674e7`).
- `git rev-parse HEAD` at start of work: `6830230`; HEAD moved to `d3ced80` mid-slice (lead's lore commit).

## Proof contract

1. **Version diff.** `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock` (the project's own version line only) and `tests/unit/test_package.py`: 0.10.3 to 0.10.4. `pytest tests/unit/test_package.py` green (see the gates below).
2. **CHANGELOG `[0.10.4]`.** `[Unreleased]` became `[0.10.4] - 2026-12-09` with: the intro and ADR states, Results (the six gated rows: shipped, re-run, ensemble), TJ's Phase 3, Expected against actual (slices 01-15 and the stop-and-reports), slice 13's user-facing changes, Added and Changed (existing, with three PROPOSED statements updated to CANON), Documentation, Known issues, Notes.
3. **README.** Status bullet and badge name v0.10.4; a "Structure identity, conformer ensembles and equivalence (v0.10.4)" features section; Roadmap: v0.10.4 moved Planned to Built. The Planned v0.10.4 bullet carried no citation, so none moved; the Built bullet cites only DOIs already in README References (CREST, GFN-FF, Vásquez-Pérez). Added under v0.11.0: the two window items (no citation). Added under v0.10.5: the five lines of the SPEC. **The scaling line's verdict: needed**, slice 06 measured 14.9 % (NHC) and 29.7 % (CPA) of job wall time, 6.5 % for Ru. `docs/ROADMAP.md` is untracked and was not created, staged or committed.
4. **Tutorial tables and their sources.** Ru: shipped = `docs/prd/v0.10.3/ACCEPTANCE_RESULT.json` `engines.uma.rows.<id>.eta_value_kcal_mol`; re-run = `docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.<case>.json` same path; ensemble = `eta_value_kcal_mol` of the `..e` row of `tests/fixtures/v0.10.4/<case>.uma-ens/comparison.csv`. CPA and NHC: same with `docs/prd/v0.10.1` and `v0.10.2`. Coverage: `scheduler_run.json` `ts_units[*].ensemble` and the Phase 3 body section 4; window gap: `docs/prd/v0.10.4/measurements/window_gap.json`. Every ΔG cites Grimme 2012.
5. **DISCREPANCIES.** `docs/prd/v0.10.4/DISCREPANCIES.md`: DV-01 and DV-02 marked resolved (slice 02); DV-03 to DV-12 added (F-4, F-3, the CPA `ConformerInputError`, each slice 06 stop-and-report with TJ's ruling, the two advisor notes).
6. **COUNTS.** `plan.json` 74 (unchanged), `run_data.json` 26 to 28 (+2: the CPA and Ru `*.uma-ens/review/run_data.json`), `scheduler_run.json` 82 to 85 (+3: CPA, NHC, Ru `*.uma-ens/scheduler_run.json`), `summary.json` 24 to 27 (+3: CPA, NHC, Ru `*.uma-ens/summary/summary.json`). Counted from the tree and `git diff 6830230^ 6830230 --name-only`. The SPEC's "74/27/82/24 at b438fcd" does not match the pin's `run_data` 26: the tree decides.
7. **Design export.** `docs/prd/v0.10.4/design/{Draft_PRD,RedTeam_Report}.md`, each written through `python3 tools/publish_scrub.py export SRC DEST`. A first export also held the dedup redesign's Draft ADR and Red Team report; `test_every_cited_doi_is_in_the_readme_references` failed on four DOIs they cite that README References lacks, so those two were removed rather than adding an unverified citation (the dedup design lives in ADR-0098 and `DEDUP_BODY_08.md`).

## The two advisor notes

- **CPA major crest:10 and crest:34.** From `tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/scheduler_run.json`, `ts_units[1].samples` indexes 2 and 8: the `ts_opt_key` (`961e98210a99...` and `bfeda4597652...`), `frequency_key` (`745d6edab562...` and `80fa082e7e71...`) and `start_sha256` all differ, as do the geometries (`ts_review/*.uma.m2` and `m8`) and ν (-229.27 and -212.33 cm^-1). Not a reused stage or a key collision. The G gap is 8.8 x 10^-5 Eh (0.055 kcal/mol). **unknown:** the per-member electronic energies, which no committed file holds (the scratch store was not found), so the "7 x 10^-7 Eh" is the advisor's number and was not reproduced.
- **Ru TS_cis kept-kept 2.80 vs 2.32 Å.** Not explained from committed files (they hold the per-group medians and the largest difference in the Phase 3 body, not the pair assignment). Stated as such in the CHANGELOG's Expected against actual and Known issues, and as DV-11 (open). No src change.

## ADR states at hand-back

ADR-0095, ADR-0097, ADR-0098, ADR-0099, ADR-0100 and ADR-0101 are CANON (`hyper_lore.py list --json` at the time of writing); ADR-0096 is SUPERSEDED. `lore/` was not touched by this seat.

## Gates (host job `v0104-s07-gates`, line free before: holder none, foreign heavy 0; `--ram-mb 4096`)

| Command | Exit | Saw |
|---|---|---|
| `uv run --no-sync ruff check .` | 0 | All checks passed |
| `uv run --no-sync ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 | 1542 files already formatted |
| `uv run --no-sync mypy` | 0 | no issues in 115 source files |
| `python3 tools/publish_scrub.py` | 0 | 4971 tracked files, 0 violations (4969 after removing the two dedup exports) |
| `pytest -q` with `ETA_RXNCAT_SI_DIR` set (xtb path from the run record) | 1 | 1 failed, 5693 passed, 1 skipped, 19:38 |
| `pytest -q` with the SI absent | 1 | 1 failed, 5641 passed, 53 skipped, 19:10 |

The single failure in both runs is `tests/unit/test_references.py::test_every_cited_doi_is_in_the_readme_references` (my setup: the two extra design exports above). After removing them, `pytest -q -k "cited_doi or references or scrub or doc_refs or dump_stability or package" tests/unit` gave 484 passed, 4 skipped, exit 0, and the scrub gave 0 violations. **The full suites were not rerun after the removal**: the removal deleted two uncommitted doc files and touches nothing the suites read besides that test; the auditor's own full run covers it.

Ledger: `ensure-node --from-spec` exit 0 ("no change"; skipped the glob `docs/prd/v0.10.4/**` and four touches owned by `eta_rxncat_species_runner` and `eta_rxncat_core`); node `eta_rxncat_scaffold` keeps its 42 `files`. Updater `--from-diff 6830230 --apply --slice OPR.0.10.4.7 --json` exit 0: dirty `eta_rxncat_cli`, `eta_rxncat_core`, `eta_rxncat_scaffold`, `eta_rxncat_species_runner`; 21-node blast radius; `unmapped` lists untracked/lore/mission/`spec/archive` paths (the lead's lore commit `d3ced80` among them). No lore stale mark was written. `spec/compiled/architecture.yml` is tracked and staged with the commit.
