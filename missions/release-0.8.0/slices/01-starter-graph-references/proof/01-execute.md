---
slice: OPR.0.8.0.1
candidate_sha: 9c77af7a8fb2cf093358401338ace335ca3343a3
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: full pytest 2951 passed; ruff, format
  oracle, mypy exit 0; ledger validate ok; 35 citations (to check)"
---

# Slice 01 builder evidence (not a QA verdict)

Start `215e8c7`; code commit `dc58189`; blast radius and progress commit `9c77af7`.

## 1. Starter

- `sha256sum PRDs/Eta-RxnCat-v0.8.0.zip` =
  `7929b123f38af107976ca6dd110eb37a097b70991288e883e8754538b4c1882d`.
- Unzipped to `docs/prd/v0.8.0/`. A member-by-member sha256 compare gave `files=39 mismatches=0`,
  only extra file `.ruff.toml` (exit 0). The 39 hashes are listed in
  `docs/prd/v0.8.0/DISCREPANCIES.md`. The plan copy is `ad092dff…`.
- `find docs/prd/v0.8.0 -name '*.py' -print0 | xargs -0 uv run ruff check --force-exclude --`: exit 0
  ("No Python files found", so the gate excludes them). The same with `ruff format --check`: exit 0.
- `DISCREPANCIES.md` has DV-01…DV-12 with mission §5 text; the Slice and Status columns are added as
  in v0.7.0. `PLAN_DISCREPANCIES.md` gains "Plan-vs-code (v0.8.0)" (five bullets) below the v0.7.0
  section; table and PD ids unchanged.

## 2. Ledger (all writes by `hyper_ledger.py ensure-node` and the updater)

| node | desc before → after | files before → after | glob entries before → after |
|---|---|---|---|
| optimize | 1997 → 1695 | 2 → 3 | 2 → 2 |
| enumerator | 1997 → 1695 | 2 → 2 | 1 → 1 |
| integration | 1993 → 1651 | 1 → 1 | 1 → 1 |
| engines | 1991 → 1694 | 3 → 3 | 3 → 3 |
| review | 1988 → 1700 | 2 → 2 | 2 → 2 |
| species_runner | 1983 → 1698 | 16 → 16 | 10 → 10 |
| scaffold | 1979 → 1689 | 34 → 35 | 5 → 5 |
| core | 1973 → 1687 | 5 → 5 | 3 → 3 |
| mapping | 1865 → 1666 | 10 → 10 | 6 → 6 |
| selectivity, cli | 1616, 1550 (left) | unchanged | unchanged |
| energetic_span (new) | 448 | 3 | 2 |
| scheduler (new) | 467 | 8 | 4 |

- Union of owned files compared with `215e8c7`: lost nothing. Added `src/eta_rxncat/_geometric_worker.py`
  (optimize) and `tests/unit/test_references.py` (scaffold).
- `eta_rxncat_energetic_span` (Module): `orchestrator/energetic_span.py`,
  `test_energetic_span*.py`, `data/energetic_span/**`; depends_on core, thermo.
- `eta_rxncat_scheduler` (Module): `scheduler.py`, `run_plan.py`, `_runlock.py`, `refine.py`,
  `test_{scheduler,run_plan,refine,resume}*.py`; depends_on core, store, selectivity,
  species_runner, optimize, engines, thermo, mapping, enumerator, energetic_span.
- Recorded overlap: all six new test globs sit inside species_runner's `tests/unit/orchestrator/**`.
- `depends_on` cycle check: none. `hyper_ledger.py validate`: ok, exit 0.
- Driver: nine compressions exit 0; the first `energetic_span` call exited 2 (shared globs); rerun
  with `--allow-shared` (new nodes and scaffold) all exit 0.
- `ensure-node --from-spec <SPEC>`: exit 0, "skipped glob touch docs/prd/v0.8.0/**" (covered by
  scaffold's `docs/**`), "no change".
- `hypergraph_updater.py --from-diff 215e8c7 --apply --slice OPR.0.8.0.1 --json`, run once after the
  code commit and a re-index: exit 0. Dirty: cli, core, hw_probe, scaffold, store. The other 12
  nodes needs_review. Lore marked stale: ADR-0067…0073 (no copy-aside grant, so the write stands).
  `unmapped`: this slice's mission/PROGRESS files, the two `.claude/*.bak-*` files and untracked
  files under `spec/archive/` and `spec/process/` (names listed by the updater; not opened).

## 3. README References

- Diff: `git diff 215e8c7 dc58189 -- README.md` (only a new `### References` under Acknowledgements;
  the `##` sections are unchanged).
- 38 entries; 3 complete (the two Kozuch papers and Uhe et al.); 35 carry `(to check)`.
- Sources: repo text (CHANGELOG, `src` docstrings, `SOURCES.md`, mission v0.3.0 slice 03 for Grimme
  *Chem. Eur. J.* 2012, 18, 9955), `pm6/PRIMARY.md`, first pages of TJ's ACR, JCC, ChemPhysChem and
  `singh2019.pdf`, and the title pages of the Liu and Paton SI PDFs (titles and authors).
- `test_identity.py` passes (in both runs below).

### (to check) list

- Title only: Mustard, Wender & Cheong 2015 (nMap).
- Volume and pages: Singh & Sunoj 2019.
- Pages after the first: Liu et al. 2013; Paton et al. 2011.
- Initials, title, later pages, DOI: Banerjee et al. 1985; Baker 1986; Bofill 1994; Horn 1987;
  Grimme 2012.
- Authors, title, year, DOI: Minnesota Solvent Descriptor Database.
- Everything (no citation in repo text): GFN2-xTB; xtb program; ALPB; MACE architecture; MACE-MP-0;
  UMA; OMol25; eSEN; PySCF; GPU4PySCF; M06-2X; 6-31G(d)/(d,p); def2; ddCOSMO; C-PCM/IEF-PCM; UFF;
  MMFF94; 3Dmol.js; geomeTRIC/TRIC; ETKDG/ETKDGv3; Kabsch; Eckart; CODATA 2018; B3LYP;
  ωB97M-V/VV10.

## 4. Citation test

- `tests/unit/test_references.py`: 11 passed. `test_an_unlisted_doi_fails_the_check` feeds a
  synthetic file with `10.9999/not-in-the-readme` and asserts the AssertionError.
- It scans 174 tracked files; the DOIs found there today are `10.1002/anie.201103998` and
  `10.1021/ja408437u`.

## 5. Required checks

| command | exit |
|---|---|
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (949 files) |
| `uv run ruff format --check .` (environment item: untracked `spec/` folders) | 1 |
| `uv run mypy` | 0 (93 source files) |
| `uv run pytest` | 0: 2951 passed, 202 deselected, 445 s |
| `uv run pytest tests/unit/test_references.py tests/unit/test_identity.py tests/unit/test_doc_refs.py tests/unit/test_media.py -v` (after the last README wording edits) | 0: 184 passed |

The full run preceded four small README wording edits (removing unsourced name expansions) and the
SPEC task ticks; the targeted rerun covers the README. No engine, GPU or E2E run.

## Deviations for the audit

1. Compression "meaning preserved" is a judgement: R-number cross-references, most test file names
   and some fine detail were dropped (most in species_runner's e2e text, core's model fields and
   enumerator). Compare `git diff 215e8c7 dc58189 -- spec/compiled/architecture.yml`.
2. The new nodes' descriptions describe code that later slices write, and say so.
3. Liu and Paton titles/authors come from SI title pages in
   `~/.hacf/eta-rxncat-hacf/incoming/e2e-5tier-20261123/si/`, outside the ETA PDF folder.
4. Not given a References entry, for a lead ruling: the D3(BJ) side result in the reference README
   (reported, not gated), the covalent radii of the clash and bond rules (taken through RDKit, no
   paper in repo text), SCF stability analysis/SOSCF, density fitting, MPtrj-type training sets.
5. Two tests beyond the SPEC's three: a case-insensitive pass case and the scan-scope table.
6. Three commits (code, blast radius, proof), the v0.7.1 pattern.

## Fix round 1

The audit failed iteration 1 on MR3 only (`qitem-20261129023522-b0ad8173`). This round changes
`README.md`, this section and the progress records. Row `qitem-20261129023541-ba455108139785e3`.

- Three `### References` entries added under "Methods and engines", all fields `(to check)`, each
  with a use line from repo text:
  - Density fitting: `engines/pyscf_gpu_cpu/engine.py:150,392-393`.
  - RDKit bond perception and covalent radii: `mapping/report.py`, `mapping/graft.py:17-21`,
    `orchestrator/ts_ensemble.py:91,171-184`, `conformers/generate.py:159`,
    `conformers/ts_sampler.py:220`, `engines/rdkit_ff.py:104`.
  - SCF internal-stability analysis: `engines/pyscf_gpu_cpu/stability.py`, `engine.py:497`.
- Horn's initials filled in: "Horn, B. K. P." (`missions/release-0.4.0/slices/03-align/SPEC.md:241`).
- The section now has 41 entries: 3 complete, 38 carrying `(to check)`.

### (to check) list, changes from section 3

- Added, everything: density fitting; RDKit bond perception and covalent radii; SCF
  internal-stability analysis.
- Horn 1987: initials removed from the list; title, later pages and DOI remain.

### Checks

| command | exit |
|---|---|
| `uv run pytest tests/unit/test_references.py tests/unit/test_identity.py -q -p no:cacheprovider` | 0: 132 passed |
| `timeout 3600 uv run pytest -q -p no:cacheprovider` (host check before: 8 GiB available, no test job in the top processes) | 0: 2951 passed, 202 deselected, 280 s |
| `uv run ruff check .` | 0 |
| `uv run ruff format --check . --extend-exclude spec/archive --extend-exclude spec/process` | 0 (950 files) |
| `uv run mypy` | 0 (93 source files) |

No engine, GPU or E2E run.

### Deviations

1. `hyper_spec.py progress --event executed` exited 4 from `audit_failed` (only `executing` is
   allowed). `executing` was then recorded, late, followed by `executed`.
2. The blast-radius updater was not rerun: the spec asks for one run, and this round changes only
   documentation.
