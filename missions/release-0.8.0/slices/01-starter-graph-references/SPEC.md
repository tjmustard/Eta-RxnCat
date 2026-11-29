---
id: OPR.0.8.0.1
slice: 01-starter-graph-references
mission: release-0.8.0
status: active
stage: wip
verified: "2026-11-29 against scaffold (hyper_scope slice create)"
created: "2026-11-29"
intent: "Log the v0.8.0 starter as reference only, compress the ledger and add the scheduler and energetic_span nodes before any code, and add README References with a test that fails on an uncited paper."
depends_on: []
hacf_schema: 1
hacf_type: MiniPRD
hacf_status: executed
node_id: eta_rxncat_scaffold
parent: null
hacf_touches: ["docs/prd/v0.8.0/**", docs/prd/PLAN_DISCREPANCIES.md, README.md, tests/unit/test_references.py, spec/compiled/architecture.yml]
hacf_oracle: [[uv, run, ruff, check, .], [uv, run, ruff, format, "--check", ., "--extend-exclude", spec/archive, "--extend-exclude", spec/process], [uv, run, mypy], [uv, run, pytest]]
lore_refs: []
hacf_legacy_source: null
hacf_legacy_order: null
---

# MiniPRD: Starter, DISCREPANCIES, graph room and README References (v0.8.0)

## Intent

Log the v0.8.0 starter as reference only, make room in the ledger before any v0.8.0 code lands, add
the two new nodes, and add README `### References` with a test that fails on an uncited paper
(mission R20, R21, R25, R42, R49; US-001, US-002, US-014; TJ citation rule, lead row
`qitem-20261128033055-a43f3094ac74ae35`).

Context the builder needs:
- **Starter (R25, DV rows):** unzip `PRDs/Eta-RxnCat-v0.8.0.zip` (sha256 `7929b123…882d`; check the
  full hash first and record it) to `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/`, byte-identical (record a
  sha256 list of the 39 files against the zip). Put the ruff gate **inside** that folder:
  `docs/prd/v0.8.0/Eta-RxnCat-v0.8.0/.ruff.toml` with exactly the two lines of
  `docs/prd/v0.7.0/Eta-RxnCat-v0.7.0/.ruff.toml` (version word changed). Check with
  `uv run ruff check --force-exclude <every starter .py path>` and the format oracle; both exit 0.
  Write `docs/prd/v0.8.0/DISCREPANCIES.md` with DV-01…DV-12 exactly as mission §5 "Starter
  discrepancies" gives them (same columns as `docs/prd/v0.7.0/DISCREPANCIES.md`). Append a
  "## Plan-vs-code (v0.8.0)" section to `docs/prd/PLAN_DISCREPANCIES.md` under the table, with the
  five mission bullets; the table, hashes and PD ids stay unchanged (v0.7.0 precedent at :57). No new
  PD row (the zip's plan copy `ad092dff…` is covered by PD-011/PD-012). Copy no starter code.
- **Ledger compression first (R21):** with `python3 .agents/scripts/hyper_ledger.py` and
  `--description-file` (never a hand edit), compress to ≤ 1700 chars, meaning preserved, these nodes
  in this order: optimize (1997), enumerator (1997), integration (1993), engines (1991), review
  (1988), species_runner (1983), scaffold (1979), core (1973), selectivity (1616 — leave), cli (1550
  — leave), mapping (1865). Record before/after counts. Store is untouched.
- **New nodes (R20):** `ensure-node --id eta_rxncat_scheduler --dimension Module` with files
  `src/eta_rxncat/orchestrator/scheduler.py`, `src/eta_rxncat/orchestrator/run_plan.py`,
  `src/eta_rxncat/orchestrator/_runlock.py`, `src/eta_rxncat/orchestrator/refine.py`,
  `tests/unit/orchestrator/test_scheduler*.py`, `tests/unit/orchestrator/test_run_plan*.py`,
  `tests/unit/orchestrator/test_refine*.py`, `tests/unit/orchestrator/test_resume*.py`, and
  `depends_on` core, store, selectivity, species_runner, optimize, engines, thermo, mapping,
  enumerator, energetic_span; description ≤ 1500. `ensure-node --id eta_rxncat_energetic_span
  --dimension Module` with `src/eta_rxncat/orchestrator/energetic_span.py`,
  `tests/unit/orchestrator/test_energetic_span*.py`,
  `tests/unit/orchestrator/data/energetic_span/**`, `depends_on` core, thermo; ≤ 1500. Add
  `src/eta_rxncat/_geometric_worker.py` to optimize's files and `tests/unit/test_references.py` to
  scaffold's files. `--files` **replaces** a list: pass the full list, check the glob count before
  and after (memory: ledger ensure-node guard), and keep the union of owned files (G15). The
  species_runner glob `tests/unit/orchestrator/**` overlaps the new globs; record the overlap.
  Validate: acyclic, `hyper_ledger.py validate` ok.
- **README References (R49):** add `### References` under `## 🙏 Acknowledgements` in `README.md`.
  The eight `##` sections and their order are pinned by `tests/unit/test_identity.py`; a `###` under
  Acknowledgements leaves them unchanged (run that test). Each entry: authors, title, journal, year,
  volume, pages, DOI link, and one line on what eta uses it for. Group: methods/engines,
  optimisation and TS search, conformers and alignment, thermochemistry, energetic span, test
  oracles and fixtures.
  - **Energetic span** (from `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm6/PRIMARY.md`, which
    read the papers): Kozuch & Shaik, Acc. Chem. Res. 2011, 44, 101 (10.1021/ar1000956); Uhe,
    Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978 (10.1002/jcc.21669); Kozuch & Martin,
    ChemPhysChem 2011, 12, 1413 (10.1002/cphc.201100137); Singh & Sunoj, J. Phys. Chem. A 2019
    (10.1021/acs.jpca.9b04284). Take titles and page ranges from PRIMARY.md / the pm6 README.
  - **Retro-cite v0.1.0–v0.7.1** only what eta's methods, parameters or oracles come from, sourced
    from repo text (CHANGELOG, `docs/prd/**/DISCREPANCIES.md`, `tests/e2e/data/**/SOURCES.md`,
    `docs/licence-inventory.md`, docstrings, lore under `lore/`), never from memory: GFN2-xTB and
    xtb, ALPB, MACE-MP-0, UMA/OMol25/eSEN (fairchem), PySCF and GPU4PySCF, M06-2X, 6-31G(d),
    PCM/ddCOSMO, geomeTRIC/TRIC, ETKDGv3 (RDKit), the quaternion superposition of ADR-0029,
    quasi-RRHO and standard-state conventions of ADR-0026, P-RFO, Liu/Houk 2013 (the Tier 3/4
    Diels–Alder fixtures), the B3LYP reference in `tests/e2e/data/reference/**/SOURCES.md`, any
    dataset. The nMap paper (10.1021/cs501828e) is already in Acknowledgements and is listed too.
  - **Accuracy:** a detail you cannot confirm from a repo source or a paper's own first page is
    written `(to check)`. List every `(to check)` entry in the handoff so the lead files one
    `question-for-tj` row. Never invent an author, page or DOI. No figures, no long quotations; the
    PDFs under `~/Documents/Project-Planning/ETA/` are read for details only and never committed.
- **Citation test (R49):** `tests/unit/test_references.py`: (1) collect every DOI matching
  `10\.\d{4,9}/[^\s)\]>"'`]+` from tracked files `**/SOURCES.md`, `docs/**/*.md` (excluding
  `docs/prd/*/Eta-RxnCat-*/**`, the verbatim starters), `tests/e2e/**/*.py`,
  `tests/integration/**/*.py` and `src/**/*.py` (`git ls-files`); each must appear in README
  `### References` (trailing punctuation stripped, case-insensitive). (2) Every References entry
  carries a DOI or the literal `(to check)`. (3) A negative test feeds the checker a synthetic file
  with an unlisted DOI and asserts it fails. The test reads files only; offline.
- **Seat rules (every slice):**
  - Set `TMPDIR=/home/tjmustard/.cache/eta-rxncat-tmp` (never /tmp). Run every framework script with
    `python3`.
  - Task 1 is `python3 .agents/scripts/hyper_codegraph.py index`, which must print `index: ok`.
  - Run `hypergraph_updater.py --from-diff <Start> --apply` **once** after the commit, re-indexing
    first. A rerun needs `git restore spec/compiled/architecture.yml` first and a disclosure.
  - Never edit `spec/compiled/architecture.yml` by hand. Never read `spec/archive/` or
    `tests/candidate_outputs/` (slices 14–16 write candidates there; they never read other seats'
    candidates).
  - The ruff format oracle is only
    `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process`.
  - Commit under this machine's git identity, ending with exactly
    `Agentic-Assistant: OpenRig (Claude Code harness) · model <model-id>` and
    `Agentic-Framework: HACF v<version> (OpenRig)`, the version read from
    `.agents/hacf-manifest.json` at commit time. No co-author trailer, never `--no-verify`.
  - Stage named files only. No push, tag or promote. Never touch `missions/release-0.7.1/`, older
    missions or `PRDs/`. Plain literal `rm -f` only, and never `rm -rf` on a computed path.
  - Ledger caps (mission R21): a description word in a node above 1700 chars is compressed for
    first, with the before and after counts in the proof. `apply-review` refuses over 2000.
  - Citations (mission R49): a paper this slice relies on for a number, equation or oracle that is
    not yet in README `### References` is added in this slice, and `tests/unit/test_references.py`
    stays green (from slice 01 on).
- **Clean room (hard rule):** never open, clone, fetch or search Eta_Scripts or nMAP. Read no
  TS-optimizer or conformer-search source (the installed `geometric` package, Sella, pysisyphus).
  geomeTRIC runs only as a black box through eta's own wrapper, making only the calls eta makes
  today (ADR-0024).
- **Licence:** no new Python or JS dependency (Cytoscape.js 3.35.0 is a vendored output asset, slice
  12); the core stays MIT/BSD.

## 1. The Confidence Mandate

**Score: 9/10.** Every step is mechanical against named files; node counts were measured at
`9bc070c` (mission R21). Residual: some retro-citation details may not be confirmable from repo
text; they are marked `(to check)` and routed to TJ, never guessed.

## Mini-requirements

1. The starter files are byte-identical to the zip; the ruff gate inside it keeps both ruff checks
   at exit 0; DV-01…DV-12 and the Plan-vs-code section exist with the PD table unchanged.
2. Every R21 node is ≤ 1700 before any later slice; the two new nodes exist with the listed files
   and edges; owned-file union preserved; ledger validates and is acyclic.
3. README `### References` lists every paper eta uses, each with a use line; `test_identity.py`
   passes unchanged.
4. `tests/unit/test_references.py` passes, and its negative case fails as designed.
5. The default suite is green.

## 3. Implementation Plan (Task List)

- [x] Index.
- [x] Starter unzip, hash list, ruff gate, DISCREPANCIES, Plan-vs-code section.
- [x] Ledger: compress (before/after counts), then the new nodes and file additions; validate.
- [x] README References from repo sources and PRIMARY.md; `(to check)` list.
- [x] `tests/unit/test_references.py` with the negative case.
- [x] Required checks; commit; updater once.

## 4. The Negative Space (Constraints)

- **DO NOT** change any `##` section of README or its order, or the PD table.
- **DO NOT** cite from memory, cite a paper eta does not use, or commit a PDF or a figure.
- **DO NOT** copy starter code into `src/` or `tests/`.
- **DO NOT** add description words before compressing (R21).

## Proof contract

- [ ] The zip sha256, the 39-file hash compare and both ruff exits (requirement 1).
- [ ] Before/after description counts, the new nodes' files and edges, the glob counts and
  `validate` output (requirement 2).
- [ ] The References diff, the `(to check)` list, and `test_identity.py` passing (requirement 3).
- [ ] `test_references.py` passing and its negative case failing as asserted (requirement 4).
- [ ] The required checks exit 0 (requirement 5).

## Source material

- Mission R20, R21, R25, R42, R49, §5 "Starter discrepancies"; TJ citation rule;
  `~/.hacf/eta-rxncat-hacf/evidence/v080-resolve/pm6/PRIMARY.md`.

## Intent visual

N/A (non-visual slice).

## Status

- compiled

## Dependencies

- None (first slice of the mission).
