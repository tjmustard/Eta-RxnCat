---
slice: OPR.0.10.0.7
candidate_sha: "8786e26"
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: ruff, format oracle, mypy, scrub exit 0;
  pytest 4881 (extras) and 4878 (no extras) passed; tutorial E2E 2 passed, 0
  skipped; verdict generated"
---

# Execute proof: OPR.0.10.0.7 tutorial, citations, docs and the v0.10.0 verdict

Builder record, not a QA verdict. `Start` is `143fbb9`. Commits in the range:

- `8786e26` fix(07-tutorial-docs-verdict): carry the gates to 0.10.0
- `bb7b55e` docs(07-tutorial-docs-verdict): cite the CREST papers in the CREST E2E
- `83617c0` docs(07-tutorial-docs-verdict): v0.10.0 tutorial, citations, docs and version
- `703b2dd` Promote v0.10.0 E2E fixtures (TJ's Phase 3)

`703b2dd` (the fixture promotion) is the lead's commit, not the builder's; it is inside the range.
The verdict block, ticks, ledger flags, progress rows and this proof follow as the closing commit.
No push, no tag. Every ΔG, ΔG‡ and ΔΔG‡ quoted is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18,
9955, DOI 10.1002/chem.201200497.

## 1. TJ's Phase 3 answer, verbatim (requirement 1)

> Done reviewing eta. All verdicts in
> 1. Promote
> 2. It's real
> 3. Write the docs and close v0.10.0

The lead's mapping ("the mapping is mine"): 1 promote (no TS rejected, so every set), 2 the CREST Cu
member m4 is a real distinct TS conformer, 3 slice 07 goes ahead and v0.10.0 closes. Nothing was
held or rejected. `cu_min.uma` (a minimum, so no row below) was confirmed good on his Cu page at
06:34Z.

The §11 and CREST-block verdict cells, from the page database export (26 of 26 good, no TJ notes):

| TS | level | TJ verdict | note |
|---|---|---|---|
| `crest_cu_ts.uma/cu_ts.cu_ts.uma.m4` | UMA | good |  |
| `crest_cu_ts.uma/cu_ts.cu_ts.uma.m3` | UMA | good |  |
| `t3.gfn2/runs/main/TS1a_n.TS1a_n.gfn2.m0` | GFN2-xTB | good |  |
| `t3.gfn2/runs/main/TS1b_n.TS1b_n.gfn2.m0` | GFN2-xTB | good |  |
| `t3.uma/runs/main/TS1a_n.TS1a_n.uma.m0` | UMA | good |  |
| `t3.uma/runs/main/TS1b_n.TS1b_n.uma.m0` | UMA | good |  |
| `t4.gfn2/runs/pruned/TS1b_n.TS1b_n.gfn2.m0` | GFN2-xTB | good |  |
| `t4.gfn2/runs/pruned/TS1b_x.TS1b_x.gfn2.m1` | GFN2-xTB | good |  |
| `t4.gfn2/runs/unmapped/TS1a_n.TS1a_n.gfn2.m0` | GFN2-xTB | good |  |
| `t4.gfn2/runs/unmapped/TS1a_x.TS1a_x.gfn2.m1` | GFN2-xTB | good |  |
| `t4.uma/runs/pruned/TS1b_n.TS1b_n.uma.m1` | UMA | good |  |
| `t4.uma/runs/pruned/TS1b_x.TS1b_x.uma.m1` | UMA | good |  |
| `t4.uma/runs/unmapped/TS1a_n.TS1a_n.uma.m0` | UMA | good |  |
| `t4.uma/runs/unmapped/TS1a_x.TS1a_x.uma.m0` | UMA | good |  |
| `t5.uma/runs/TS_dma_N/TS_dma_N.N_14_prime.uma.m1` | UMA | good |  |
| `crest_t5.uma/TS_dma_N.N_14_prime.uma.m7` | UMA | good |  |
| `t5.uma/runs/TS_dma_N14/TS_dma_N14.N_14.uma.m0` | UMA | good |  |
| `crest_t5.uma/TS_dma_N14.N_14.uma.m7` | UMA | good |  |
| `t5.uma/runs/TS_dma_O/TS_dma_O.O_13.uma.m1` | UMA | good |  |
| `crest_t5.uma/TS_dma_O.O_13.uma.m6` | UMA | good |  |
| `t5.uma/runs/TS_proline_N/TS_proline_N.N_Anti_12.uma.m1` | UMA | good |  |
| `crest_t5.uma/TS_proline_N.N_Anti_12.uma.m1` | UMA | good |  |
| `crest_loose_pucker.uma/TS_proline_N.N_Anti_12.uma.loose` | UMA | good |  |
| `cu_ts.gfn2/cu_ts.cu_ts.gfn2.m0` | GFN2-xTB | good | carried over from his 06:34Z Cu-page mark |
| `cu_ts.uma/cu_ts.cu_ts.uma.m0` | UMA | good | carried over from his 06:34Z Cu-page mark |
| `cu_ts.uma/cu_ts.cu_ts.uma.m2` | UMA | good | carried over from his 06:34Z Cu-page mark |

## 2. Tutorial and its E2E (requirement 2)

`docs/tutorials/openconf-conformers.md`; `tests/e2e/test_tutorial_openconf.py` runs 5
marked blocks verbatim and checks that every other bash block but the setup is marked not run
(3 blocks: the UMA Cu minimum, CREST provisioning, the CREST run).

Host line (verdict run at `8786e26`):

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job s07-tutorial_e2e \
  --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<hostcheck> && systemd-run --user --scope
  -p MemoryMax=3G -p MemorySwapMax=0 timeout 3600 uv run --no-sync pytest
  tests/e2e/test_tutorial_openconf.py -m "e2e and xtb" -v -rs'
```

`ETA_RXNCAT_XTB` set. Exit 0: `2 passed in 413.63s (0:06:53)`.

First run (before commit 1): exit 1. All 5 blocks exited 0; the test's own last assertion
iterated `nodes` (a mapping) as a list. Fixed; an assertion that the Cu TS member passed validation
was added.

The recorded Cu minimum the tutorial shows is slice 09's, not slice 05's as R20 words it. The
tutorial's CREST table holds only acceptance-row values (the "distinct" counts are in slice 12's
proof, not in the record).

## 3. Citations (requirements 3 and 9)

Crossref (`api.crossref.org/works/<doi>`, generic client name), after the gate:

```
10.1039/C9CP06869D
  title: Automated exploration of the low-energy chemical space with fast quantum chemical methods
  journal: Physical Chemistry Chemical Physics
  year/vol/issue/page: 2020 22 14 7169-7192
  authors: Pracht, Philipp; Bohle, Fabian; Grimme, Stefan
10.1063/5.0197592
  title: CREST—A program for the exploration of low-energy molecular chemical space
  journal: The Journal of Chemical Physics
  year/vol/issue/page: 2024 160 11 114110
  authors: Pracht, Philipp; Grimme, Stefan; Bannwarth, Christoph; Bohle, Fabian; Ehlert, Sebastian; Feldmann, Gereon; Gorges, Johannes; Müller, Marcel; Neudecker, Tim; Plett, Christoph; Spicher, Sebastian; Steinbach, Pit; Wesołowski, Patryk A.; Zeller, Felix
10.1021/acs.jcim.5b00522
  title: Torsion Library Reloaded: A New Version of Expert-Derived SMARTS Rules for Assessing Conformations of Small Molecules
  journal: Journal of Chemical Information and Modeling
  year/vol/issue/page: 2016 56 1 1-5
  authors: Guba, Wolfgang; Meyder, Agnes; Rarey, Matthias; Hert, Jérôme
10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X
  title: MMFF VI. MMFF94s option for energy minimization studies
  journal: Journal of Computational Chemistry
  year/vol/issue/page: 1999 20 7 720-729
  authors: Halgren, Thomas A.
10.1021/acs.jcim.5b00654
  title: Better Informed Distance Geometry: Using What We Know To Improve Conformation Generation
  journal: Journal of Chemical Information and Modeling
  year/vol/issue/page: 2015 55 12 2562-2574
  authors: Riniker, Sereina; Landrum, Gregory A.
10.1002/(SICI)1096-987X(199604)17:5/6<490::AID-JCC1>3.0.CO;2-P
  title: Merck molecular force field. I. Basis, form, scope, parameterization, and performance of MMFF94
  journal: Journal of Computational Chemistry
  year/vol/issue/page: 1996 17 5-6 490-519
  authors: Halgren, Thomas A.
10.1021/ja00051a040
  title: UFF, a full periodic table force field for molecular mechanics and molecular dynamics simulations
  journal: Journal of the American Chemical Society
  year/vol/issue/page: 1992 114 25 10024-10035
  authors: Rappe, A. K.; Casewit, C. J.; Colwell, K. S.; Goddard, W. A.; Skiff, W. M.
10.1021/ja0464746
  title: Origins of Selectivities in Proline-Catalyzed α-Aminoxylations
  journal: Journal of the American Chemical Society
  year/vol/issue/page: 2004 126 43 13912-13913
  authors: Cheong, Paul Ha-Yeon; Houk, K. N.
10.1002/chem.201200497
  title: Supramolecular Binding Thermodynamics by Dispersion‐Corrected Density Functional Theory
  journal: Chemistry – A European Journal
  year/vol/issue/page: 2012 18 32 9955-9964
  authors: Grimme, Stefan
10.1021/acs.jctc.8b01176
  title: GFN2-xTB─An Accurate and Broadly Parametrized
Self-Consistent Tight-Binding Quantum Chemical Method with Multipole
Electrostatics and Density-Dependent Dispersion Contributions
  journal: Journal of Chemical Theory and Computation
  year/vol/issue/page: 2019 15 3 1652-1671
  authors: Bannwarth, Christoph; Ehlert, Sebastian; Grimme, Stefan
10.1002/anie.202004239
  title: Robust Atomistic Modeling of Materials, Organometallic, and Biochemical Systems
  journal: Angewandte Chemie International Edition
  year/vol/issue/page: 2020 59 36 15665-15673
  authors: Spicher, Sebastian; Grimme, Stefan
10.1021/ja408437u
  title: Diels–Alder Reactivities of Strained and Unstrained Cycloalkenes with Normal and Inverse-Electron-Demand Dienes: Activation Barriers and Distortion/Interaction Analysis
  journal: Journal of the American Chemical Society
  year/vol/issue/page: 2013 135 41 15642-15649
  authors: Liu, Fang; Paton, Robert S.; Kim, Seonah; Liang, Yong; Houk, K. N.
10.52202/085713-4310
  title: UMA: A Family of Universal Models for Atoms
  journal: Advances in Neural Information Processing Systems 38
  year/vol/issue/page: 2025 None None 143528-143564
  authors: Wood, Brandon; Dzamba, Misko; Fu, Xiang; Gao, Meng; Shuaibi, Muhammed; Barroso-Luque, Luis; Abdelmaqsoud, Kareem; Gharakhanyan, Vahe; Kitchin, John; Levine, Daniel; Michel, Kyle; Sriram, Anuroop; Cohen, Taco; Das, Abhishek; Sahoo, Sushree; Rizvi, Ammar; Ulissi, Zachary; Zitnick, Larry
10.1021/acs.jpca.1c09336
  title: Olefin Metathesis Catalyzed by a Hoveyda–Grubbs-like Complex Chelated to Bis(2-mercaptoimidazolyl) Methane: A Predictive DFT Study
  journal: The Journal of Physical Chemistry A
  year/vol/issue/page: 2022 126 5 720-732
  authors: Martínez, J. Pablo; Trzaskowski, Bartosz
```

`tests/unit/test_references.py` passed in both default-suite runs. The two Pracht DOIs are in README
References, in the tutorial's CREST section, in CHANGELOG `Added` and in the docstring of
`tests/e2e/test_crest_stage.py` (`bb7b55e`: no CREST test docstring cited them before).

## 4. Version (requirement 4)

0.10.0 in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `tests/unit/test_package.py`, `uv.lock`
and the README badge. `test_package.py` passed in both default-suite runs. `uv lock --check` exit 0.

## 5. CHANGELOG and README (requirements 5, 6, 9)

CHANGELOG `[0.10.0]`: Breaking (Python 3.11 dropped; openconf default; results differ, TS ensembles;
the Python note), Added (including the opt-in CREST sampler, not Breaking), Changed, Notes (s-cis
cause, proline_N, pinned-bounds dropped), TJ decisions, Phase 3, Known issues.

README lines added (excerpt of `git diff 143fbb9 HEAD -- README.md`):

```
+- openconf as the default conformer search, frozen atoms, metal-complex species and an opt-in CREST transition-state sampler (v0.10.0).
+    <a href="https://github.com/tjmustard/Eta-RxnCat/releases/latest"><img src="https://img.shields.io/badge/release-v0.10.0-blue" alt="Latest Release"/></a>
+runs all five fixture tiers through one harness; `v0.10.0` searches conformers with openconf,
+CREST. Everything beyond it is listed under
+### openconf conformer search and CREST (v0.10.0)
+The release record is [ACCEPTANCE_RESULT.json](docs/prd/v0.10.0/ACCEPTANCE_RESULT.json), and the
+- **CREST, opt-in** (`sampler: crest`): a CREST 3.0.2 binary you provide samples transition-state
+**Known issues** (details and evidence in the [CHANGELOG](CHANGELOG.md)):
+> [`docs/licence-inventory.md`](docs/licence-inventory.md). `sampler: crest` needs the CREST
+> 3.0.2 binary (`binary=`, `ETA_RXNCAT_CREST` or `PATH`).
+- **v0.10.0**: openconf as the default conformer search, frozen atoms, metal-complex species, a copper transition-state example and CREST as an opt-in transition-state sampler.
+- **v0.11.0**: TS validation with human verdicts (option C; TJ Q-P4, Q-C1…Q-C8). An automatic first pass checks each TS's geometry, its one imaginary mode and what that mode moves, and its bond-dista
+- **CREST**: CREST opt-in TS sampler in v0.10.0; CREST as a general fallback for all molecules (TJ Q-R2) in a later release.
+- GFN-FF. Spicher, S.; Grimme, S. Robust Atomistic Modeling of Materials, Organometallic, and Biochemical Systems. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665–15673. DOI: [`10.1002/anie.202004239`]
+#### Planned case studies
+- Ru case study. Martínez, J. P.; Trzaskowski, B. Olefin Metathesis Catalyzed by a Hoveyda–Grubbs-like Complex Chelated to Bis(2-mercaptoimidazolyl) Methane: A Predictive DFT Study. *J. Phys. Chem. A
```

CHANGELOG CREST lines (excerpt of `git diff 143fbb9 HEAD -- CHANGELOG.md`):

```
+ensembles, adds frozen atoms, metal-complex species and a copper TS, and adds CREST as an opt-in TS
+- **CREST 3.0.2 as an opt-in TS sampler** (`sampler: crest`, `crest_method: gfnff|gfn2`), with a
+  user-provided binary, a per-run cache of CREST's raw output, a post-placement bond and clash
+  check, no fallback on failure, and a `crest_vs_openconf` comparison step. Not Breaking: the
+  default is unchanged (TJ CREST Q1 A; `test_crest_options.py`, `test_crest_sampler.py`,
+  `test_crest_wiring.py`, `test_crest_cache.py`, `test_crest_ensemble.py`; `crest_t5_uma`,
+  `crest_cu_ts_uma`, `crest_loose_pucker_diagnostic`). CREST: Pracht, P. et al. *J. Chem. Phys.*
+- **Pinned-bounds ETKDG is dropped**, from v0.10.0 and from the v0.10.2 slot (TJ CREST Q6 A). It
+- **CREST Q1 A** opt-in, openconf stays the default; **Q2 A** keep the frozen-atom definition and
+his earlier copper page, where he also confirmed the copper minimum). The CREST copper member is
+- **proline_N gets no second transition state** from openconf (`proline_n_openconf`), and CREST's
+  five searched starts also merged into the one saddle (`crest_t5_uma`).
+- **UMA memory.** The Tier 5 CREST run on UMA peaked at 6770 MiB resident, above its 6400 MB host
+- **A loose pucker was not located as a transition state**: the one search from CREST's other-pucker
+  start relaxed back to the seed (`crest_loose_pucker_diagnostic`).
```

The tutorial's CREST section is `docs/tutorials/openconf-conformers.md`, "5. CREST for transition
states (opt-in)": provisioning with the full sha256, `sampler: crest` and `crest_method`, the three
unkeyed runtime variables, the cache reason, the approximate freeze, the measured table, the
loose-pucker finding with TJ's decision, and two blocks marked not run.

**FINDING (R21 mismatch, lead ruling 14:11Z: state the expectation, then what was measured).** R21
expects TS ensembles to shrink and every selectivity to move. Measured: every Tier 3 and 4 TS
ensemble holds one member on both versions; the Tier 4 ΔΔG‡ values change by less than 0.001
kcal/mol; the Tier 5 UMA dimethylamine gap is −6.85 kcal/mol on both. The CHANGELOG says both and is
not reworded to fit.

README had no earlier "v0.12.0, CREST" line and no Known issues section before this slice; the CREST
line and the section are new. CHANGELOG's 0.9.0 and older entries are unchanged.

## 6. DISCREPANCIES and design export (requirement 7)

DV-01 to DV-05 are marked resolved (DV-05: pinned-bounds dropped, TJ CREST Q6 A).

`python3 tools/publish_scrub.py export SOURCE DESTINATION`, five calls, exit 0 each. Sources: three
from the lead's precompile copy of `spec-archive/20261203_084242_release_0_10_0/` (their sha256
equal the mission NOTES; seats cannot read that directory in `spec/archive/`), two from
`spec/archive/20261203_210058_release_0_10_0_replan6/`.

| File | sha256 |
|---|---|
| `docs/prd/v0.10.0/design/Draft_PRD.md` | `801d11db6637886a0cb0ded21e05fdd28d779a91d0f055d0b7334712e6fad9cf` |
| `docs/prd/v0.10.0/design/Draft_PRD_replan6.md` | `273096840eb48b548d789033fc6a903f3f02881b8b4a2e2597d6523e3e39e233` |
| `docs/prd/v0.10.0/design/RedTeam_Report.md` | `0a47e8cb266d06ae459c6e8cac635d917e984637cd4be09255f2728b1d773899` |
| `docs/prd/v0.10.0/design/RedTeam_Report_replan6.md` | `750c1fa2b62e179eb991e230bd8dd786a3bbb85a3a1c6ab8854616ea5fe01f2e` |
| `docs/prd/v0.10.0/design/RedTeam_Report_rev1.md` | `b31e6e51314e3d021079a1fedc5af827c6a8021826fff6764dc0249ef54d03d0` |

Placeholder check: every `<seat>`, `<home>`, `<queue-item>` and `<planning>` sits inside a code span
or fence (24 placeholders, 0 bare) after the one fix in deviation 2.

## 7. Verdict and required checks (requirement 8)

Evidence directory `verdict-0100`, run sha `8786e26445d56e880dac9689a38085c859c9f33c`, clean tracked tree.
`python3 tests/e2e/acceptance_record_v0100.py verdict docs/prd/v0.10.0/ACCEPTANCE_RESULT.json
<evidence>` exit 0 (71 lines added, none changed):

```json
{
 "verdict_run_sha": "8786e26445d56e880dac9689a38085c859c9f33c",
 "checks": {
  "ruff_check": {
   "exit": 0,
   "seen": "All checks passed!"
  },
  "ruff_format": {
   "exit": 0,
   "seen": "1276 files already formatted"
  },
  "mypy": {
   "exit": 0,
   "seen": "Success: no issues found in 107 source files"
  },
  "publish_scrub": {
   "exit": 0,
   "seen": "publish scrub: 4049 tracked files: 0 violations"
  }
 },
 "suites": {
  "default": {
   "passed": 4881,
   "failed": 0,
   "errors": 0,
   "skipped": 1,
   "deselected": 254,
   "wall_s": 772.333,
   "exit": 0
  },
  "default_noextras": {
   "passed": 4878,
   "failed": 0,
   "errors": 0,
   "skipped": 4,
   "deselected": 254,
   "wall_s": 574.079,
   "exit": 0
  },
  "tutorial_e2e": {
   "passed": 2,
   "failed": 0,
   "errors": 0,
   "skipped": 0,
   "deselected": 0,
   "wall_s": 413.631,
   "exit": 0
  }
 },
 "status": "pass"
}
```

Skips in the default suites:

```
SKIPPED [1] tests/unit/cli/test_cli.py:229: torch is installed in this environment; the real skip path cannot be observed
SKIPPED [1] tests/unit/engines/test_engine_keying.py:277: uma_direct weights not provisioned: No module named 'fairchem'
SKIPPED [1] tests/unit/engines/test_engine_keying.py:277: esen_omol25 weights not provisioned: No module named 'fairchem'
SKIPPED [1] tests/unit/engines/test_engine_keying.py:286: fairchem is not installed
SKIPPED [1] tests/unit/engines/test_engine_keying.py:431: fairchem is not installed
```

Host lines for the suites: `... hacf-host.py job run --job s07-<suite> --rig eta-rxncat-hacf
--ram-mb 4096 -- bash -c '<hostcheck> && timeout 3600 <pytest>'`, exit 0 each; the no-extras fork is a
scratch venv built from `uv export --frozen` (numpy 2.5.5; the repo `.venv` stays 2.4.6). Both host
checks reported ok.

**Red run, kept as `verdict-0100-red-bb7b55e`:** the first chain at `bb7b55e` stopped at the default
suite: `8 failed, 4871 passed, 1 skipped, 254 deselected, 4 warnings in 778.59s (0:12:58)`. Causes and fixes (`8786e26`, lead rulings 15:12Z):

1. `test_dump_stability` COUNTS predated `703b2dd`: now 74/24/76/18 = the `143fbb9` counts plus the
   88 files that commit added; all 88 re-dump byte-equal.
2. `test_identity` (6 tests): 0.10.0 had no roadmap position. 0.10.0 added to `PLAN_VERSIONS`;
   `test_roadmap_position`'s pins moved with it. Old-vs-new check: three mutants of
   `roadmap_position` (no point-release mapping, unknown maps to last, one-digit patch) are each
   caught by the new pins. The README GPU claim failed for the same cause only (no position, so no
   GPU record was looked up); no README wording changed.
3. `test_references`: the exported `RedTeam_Report.md` cites 10.1021/acs.jpca.1c09336. Verified on
   Crossref (above) and added to README References under "Planned case studies".

A chain at `83617c0` was stopped by the builder during the scrub check, before any heavy job, to add
the CREST citations of section 3.

## 8. Files changed by the builder (`703b2dd..8786e26`)

```
 CHANGELOG.md                                                        | 132 ++++++-
 README.md                                                           |  58 +++-
 docs/prd/v0.10.0/DISCREPANCIES.md                                   |  12 +-
 docs/prd/v0.10.0/design/Draft_PRD.md                                | 536 ++++++++++++++++++++++++++++
 docs/prd/v0.10.0/design/Draft_PRD_replan6.md                        | 635 ++++++++++++++++++++++++++++++++++
 docs/prd/v0.10.0/design/RedTeam_Report.md                           | 526 ++++++++++++++++++++++++++++
 docs/prd/v0.10.0/design/RedTeam_Report_replan6.md                   | 444 ++++++++++++++++++++++++
 docs/prd/v0.10.0/design/RedTeam_Report_rev1.md                      | 330 ++++++++++++++++++
 docs/tutorials/openconf-conformers.md                               | 359 +++++++++++++++++++
 missions/release-0.10.0/PROGRESS.md                                 |   2 +-
 missions/release-0.10.0/slices/07-tutorial-docs-verdict/PROGRESS.md |   5 +-
 missions/release-0.10.0/slices/07-tutorial-docs-verdict/SPEC.md     |   2 +-
 pyproject.toml                                                      |   2 +-
 src/eta_rxncat/__init__.py                                          |   2 +-
 tests/e2e/acceptance_record_v0100.py                                |  75 +++-
 tests/e2e/test_acceptance_record_v0100.py                           |  59 ++++
 tests/e2e/test_crest_stage.py                                       |   5 +
 tests/e2e/test_tutorial_openconf.py                                 |  86 +++++
 tests/unit/test_dump_stability.py                                   |   2 +-
 tests/unit/test_identity.py                                         |  13 +-
 tests/unit/test_package.py                                          |   4 +-
 uv.lock                                                             |   2 +-
 22 files changed, 3264 insertions(+), 27 deletions(-)
```

## Deviations for the auditor

1. `uv.lock`: only eta's version line was edited by hand (lead ruling A, 14:42Z); `uv lock --check`
   exit 0. A plain `uv lock` also removed two `cuda-bindings` 12.9.11 `win_amd64` wheel lines.
2. Design export: two backticks removed by hand from one line of the exported `Draft_PRD.md`
   (lead ruling A). The export tool wraps a placeholder in backticks inside an existing code span,
   which leaves it bare. Tool not patched; noted for polish after v0.10.0.
3. Outside `hacf_touches` (accepted by the lead): `tests/unit/test_identity.py`,
   `tests/unit/test_dump_stability.py`.
4. The acceptance generator had no verdict step; one was added with tests (checks: ruff, format,
   mypy, publish scrub; suites: default in both forks and the tutorial E2E, which may not skip). It
   does not hold v0.9.0's Tier X and `ETA_RXNCAT_ACCEPTANCE=1` suites, which this SPEC does not ask
   for.
5. R20 says the Cu minimum result is slice 05's; the record's is slice 09's (section 2).

## Fix round 1 (audit 07 FAIL, iteration 1: requirement 9)

Start `4a2917b` (the audit's FAIL record). Fix commit `fdd2ccf`. Section 3 above said the CREST
papers were re-cited in the CREST E2E docs; only `test_crest_stage.py` was. Both are now also in:

| File | `5.0197592` | `C9CP06869D` |
|---|---|---|
| `tests/e2e/loose_pucker_diagnostic.py` (module docstring) | 1 | 1 |
| `tests/e2e/data/e2e9/SOURCES.md` (CREST plan note) | 1 | 1 |
| `tests/e2e/data/openconf_cu/SOURCES.md` (CREST plan note) | 1 | 1 |
| `tests/data/crest/SOURCES.md` (outside `hacf_touches`; lead accepted) | 1 | 1 |

Also (optional, lead allowed): the docstring of `tests/e2e/test_tutorial_openconf.py` re-cites
openconf and the papers its blocks use. Only docstrings and notes changed, so no full suite was run.

Checks at `fdd2ccf`: `ruff check .` 0; the format oracle 0; `mypy` 0 (107 files);
`python3 tools/publish_scrub.py` 0 (4050 files); `pytest` on `test_references.py`,
`test_loose_pucker_diagnostic.py`, `test_cu_plans.py`, `test_crest_sampler.py`,
`test_e2e9_tier5_data.py`, `test_dump_stability.py`, `test_identity.py`: 473 passed, 2 deselected;
the tutorial test's block-count case (`-m e2e -k every_bash_block`): 1 passed. The tutorial's GFN2
case was not rerun (docstring only).

Close-out: the `executing` event was recorded after the fix commit, not before the first edit.
Updater once, `--from-diff 4a2917b --apply`: exit 0; one node moved from `dirty` to `needs_review`.
No ledger node lists any of the five files, so its node list comes from the code graph.
`ensure-node`: exit 2, no `node_id`.
