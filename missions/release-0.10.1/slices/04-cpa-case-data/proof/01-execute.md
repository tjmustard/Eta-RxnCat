---
slice: OPR.0.10.1.4
candidate_sha: 6cd79ec
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: case check exit 0; full suites exit 0 in
  both numpy forks; four XYZ files byte-equal to the mission pins"
---

# Slice 04 builder evidence (not a QA verdict)

Code commit `6cd79ec`, Start `3e88d1b`. `3f5b39c` (slice 02 close-out) and `c63e8e3` (NOTES.md
only) landed during the build and are inside `Start..6cd79ec`; neither is this slice's work.
Offline only: no engine was run. PM results were read from the precompute runner's records.

## Requirement 1: transcription

- Procedure (mission R6), from the planning copies whose sha256s equal the mission pins:
  `pdftotext -bbox -f P -l P` per page, words split at the page mid-x, lines grouped by `yMin`
  (scratch script `python3 -I columns.py <pdf> <first> <last>`), then a scratch parser
  (`python3 -I build_xyz.py <scratch> <outdir>`). Never `-layout`. No other seat's extract was read.
- XYZ sha256, each equal to its pin: A-1 `2efcbf9e...c507`, TS-1-major `6966584a...996c`,
  TS-1-minor `23cdfc2a...9f21`, B-1 `2c78935a...23c2`.
- The four precompute input structures hold exactly the committed coordinates.
- `sha256_a` and `sha256_b` are the sha256 of the quote's NFC UTF-8 bytes (mission R6), 19 values;
  `sha256_a` from the mission's pinned strings, `sha256_b` from this extraction.
  `test_transcription_hashes_are_of_the_quote_bytes` recomputes them.
- L4 (-11.0) was read from the raster of SI Figure S1.

## Requirement 2: case check

`uv run --no-sync eta-rxncat case check tests/e2e/data/cases/cpa-aza-cope-falcone2021/case.yaml`
printed `OK <case>`, exit 0. C1 1.2592, C1b 1.2129, C3 -11.029 match; C2 22.011 against the printed
21.9 is the confirmed known mismatch on L3 (`confirmation_ref` "Q-S1"). `case.yaml` sha256
`21047658...7584`. Every other value is `unconfirmed`.

## Requirement 3: M1 and plans

| Minimum | H13 on | N7-H13 / O31-H13 (A) | Form |
|---|---|---|---|
| A-1 | O31 | 1.676 / 1.020 | neutral acid + imine |
| B-1 | N7 | 1.078 / 1.540 | iminium + phosphate |

`DetermineBonds`, `_check_seed` and the perceived-against-SMILES bond comparison passed for both,
with no hand edit; the XYZ files are unchanged. Both plans pass `load_run_plan` and `bind_plan`
offline; a seeds-only pool is exactly the one seed for A-1 and B-1 on both plans.

Q-V1, the person's answer verbatim: "A: Per-node 1.55–2.55 Å (Rec)". Applied as
`forming_window_angstrom: [1.55, 2.55]` on both TS bindings of both plans; no global window changed.

T9: `perceive_bonds` before and after on the PM2b B-1 minima: UMA and GFN2 both keep N7-H13, form
no O31-H13 and change no bond. GFN2 moves O31-H13 from 1.540 to 1.423 A. `topology_policy` stays
`gate`; K2 stays gated. This agrees with the PM2b readout in the mission's NOTES.md (`c63e8e3`).

## Requirement 4: PM record and windows

`tests/e2e/derive_case_pm.py` wrote `docs/prd/v0.10.1/measurements/PM.json` (sha256
`c700da16ccf045c579f138a059aa849b8ff4f0bd3fdd266ba3c4b4410e5e8c79`) from 15 `result.json` files at
eta `e946532`, each with its sha256 and a `<home>` path.

- K1: values 23.4198 and 26.8592; [floor(23.4198 - 1.5), ceil(26.8592 + 1.5)] = [21.9, 28.4].
- K2: values -9.1027 and -6.796; [floor(-9.1027 - 1.5), ceil(-6.796 + 1.5)] = [-10.7, -5.2].

## Requirements 5-6: documents and the early row

SOURCES.md, the licence-inventory "Third-party data" table, one README reference.
`tests/unit/test_references.py` green after staging. Early row body:
`<home>/.cache/eta-rxncat-tmp/exec0101-04/early-transcription-row.md` (the lead sends it).

## Checks

- Full suites through `hacf-host.py job run --ram-mb 4096`, host check ok in each slot, both job
  exit 0, on HEAD `3f5b39c` plus the then uncommitted slice files (the committed data and tests did
  not change afterwards):
  - extras fork (numpy 2.4.6), `uv run --no-sync pytest -q -p no:cacheprovider`: 4450 passed,
    1 skipped, 248 deselected.
  - no-extras fork (numpy 2.5.5, scratch venv outside any worktree, removed after): 4447 passed,
    4 skipped, 248 deselected.
- With the files staged: casestudy tests and `test_references` 133 passed; `ruff check .` 0;
  `ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` 0; `mypy` 0
  (109 files); `python3 tools/publish_scrub.py` 0 (3390 files, 0 violations); `case check` 0;
  `hyper_spec.py lint` ok.

## Ledger

- `hyper_codegraph.py index`: `index: ok`.
- `hyper_ledger.py ensure-node --from-spec <spec>`: exit 0. It skipped the three globs and three
  files owned by other nodes (`derive_case_pm.py`: species_runner; the licence inventory and
  README: scaffold) and appended `spec/compiled/architecture.yml` to `eta_rxncat_casestudy`.
- `hyper_ledger.py ensure-node --id eta_rxncat_casestudy --files
  'src/eta_rxncat/casestudy/**,tests/unit/casestudy/**'`: the ledger file is then unchanged.
- `hypergraph_updater.py --from-diff 3e88d1b --apply --slice OPR.0.10.1.4 --json`: exit 0, once.
  Dirty: casestudy, scaffold, species_runner. Radius adds cli, integration, reporting, review,
  scheduler, selectivity. `lore_stale_candidates`: none. Mission files, `.claude` backups,
  `spec/archive/**` and `spec/process/**` paths are `unmapped`.

## For the auditor to rule on

1. The slice SPEC's context says the transcription sha256 is of "canonical JSON"; mission R6 says
   the quote's NFC UTF-8 bytes. R6 is followed (lead's note).
2. Mission §5 wording for K1g-K5g is read as the GFN2-plan mirrors of K1-K5 (K3g against L5).
3. Minimum structures carry `index_order: si` (their XYZ order); the graph's minima templates are in
   `AddHs(SMILES)` order.
4. Mission ids L3' and L4' are `L3p` and `L4p` (the id type refuses a prime).
5. The L1/L2 and L3 article quotes join two printed lines with their superscripts inline.
6. XYZ comment line: I generated the page range both as `p.S206-S208` and as `p.206-208`; only the
   first matched the pins and is committed. Coordinates were identical in both.
7. The case data, the PM record and `derive_case_pm.py` are in no casestudy glob.
8. Process order: the `executing` progress event and the Task 1 index were run after the first
   edits, not before.
