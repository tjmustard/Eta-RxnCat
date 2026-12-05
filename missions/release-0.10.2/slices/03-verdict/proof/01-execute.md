---
slice: OPR.0.10.2.3
candidate_sha: 885a5fa
artifact_type: guard
verdict: CLEAR
money_evidence: "builder evidence only: suites 5203/1 and 5200/4 at 276f764,
  scrub 0, no engine run"
---

# Slice 03 builder evidence (not a QA verdict): the v0.10.2 verdict

Start `85d17d4`. Commits `03fd6ac` (release files), `276f764` (dump-pin counts), `885a5fa` (verdict).
No engine ran. Every ΔG, ΔG‡ and ΔΔG‡ is quasi-RRHO: Grimme, Chem. Eur. J. 2012, 18, 9955, DOI
10.1002/chem.201200497.

## 1. Version and CHANGELOG (requirement 1)

```diff
diff --git a/pyproject.toml b/pyproject.toml
index 19fd91b..c53586f 100644
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -6,3 +6,3 @@ build-backend = "hatchling.build"
 name = "eta-rxncat"
-version = "0.10.1"
+version = "0.10.2"
 description = "Permissively licensed computational catalysis and reaction-mechanism workflow library."
diff --git a/src/eta_rxncat/__init__.py b/src/eta_rxncat/__init__.py
index c632f90..6c4b352 100644
--- a/src/eta_rxncat/__init__.py
+++ b/src/eta_rxncat/__init__.py
@@ -2,2 +2,2 @@
 
-__version__ = "0.10.1"
+__version__ = "0.10.2"
diff --git a/uv.lock b/uv.lock
index 7fba2fa..a5ebde0 100644
--- a/uv.lock
+++ b/uv.lock
@@ -590,3 +590,3 @@ wheels = [
 name = "eta-rxncat"
-version = "0.10.1"
+version = "0.10.2"
 source = { editable = "." }
```

`uv lock --check`: exit 0. No `uv sync` and no syncing `uv run`.

CHANGELOG `[0.10.2] - 2026-12-05`: slice 04's `[Unreleased]` heading renamed, its Fixed and Changed
lines unchanged (one version bullet added under Changed); five Known issues (GFN2 expected against
actual, σ provisional, the proton move, the G-2 product gap in M-1's wording, the broader
automorphism fix). Phase 3 block: TJ's words "NHC TS done" (2026-12-05), the three confirmations
(UMA TS5RR, UMA TS5SS, GFN2 TS5RR report-only), page doc `verdicts/nhc-v0102-phase3` version 4,
promotion A, `fc4a936` promoted as `048cffb`.

## 2. README (requirement 2)

Case studies: a new Features subsection `Case studies (v0.10.2)`, the pitch bullet, the intro
sentence and the badge; v0.10.1's "One case so far" now reads "The first case". The scope change is
stated in the new subsection and in the Built line's description.

Roadmap diff:

```diff
@@ -698,3 +724,10 @@ higher total (a count moved between files is written, then fails the checks unti
 - **v0.10.1**: the case-study harness, the literature-value policy and the first catalyst-family
-  case, organocatalysis (the CPA-catalysed 2-aza-Cope).
+  case, organocatalysis (the CPA-catalysed 2-aza-Cope): Falcone, B. N.; Grayson, M. N. *Org.
+  Biomol. Chem.* **2021**, *19*, 3656–3664, DOI:
+  [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a).
+- **v0.10.2**: the second catalyst-family case, an N-heterocyclic-carbene-catalysed Michael
+  addition: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); and Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi,
+  Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*, 6506–6510, DOI:
+  [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620). With it, one small
+  product-code fix: a seeds-only transition-state ensemble builds no relabelling table.
 
@@ -704,9 +737,12 @@ The full plan is `PRDs/Eta-RxnCat_Living_Master_Plan.md`.
 
-- **v0.10.x**: more catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page. Each family's case is chosen at planning from these published studies:
-  - **v0.10.2**: NHC: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); Yu, Y. et al. *J. Phys. Chem. A* **2025**, *129*, 10507–10515, DOI: [`10.1021/acs.jpca.5c06433`](https://doi.org/10.1021/acs.jpca.5c06433);
+- **v0.10.x**: more catalyst-family case studies, one point release per family, each with a tutorial, an E2E that runs the tutorial, and a review page. Each family's case is chosen at planning from these published studies. v0.10.4 is a release of its own, for charged-species support:
   - **v0.10.3**: Ru: Peschek, N.; Wannowius, K.-J.; Plenio, H. *ACS Catal.* **2019**, *9*, 951–959, DOI: [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445); Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336);
-  - **v0.10.4**: Pd, where charged-species support lands: Melvin, P. R. et al. *Organometallics* **2017**, *36*, 3664–3675, DOI: [`10.1021/acs.organomet.7b00642`](https://doi.org/10.1021/acs.organomet.7b00642); and, as a reference only, with no data taken from it, Kim, S.-T.; Kim, S.; Baik, M.-H. *Chem. Sci.* **2020**, *11*, 1017–1025, DOI: [`10.1039/c9sc03095f`](https://doi.org/10.1039/c9sc03095f);
-  - **v0.10.5**: Rh/Ir: Faiges, J. et al. *Organometallics* **2021**, *40*, 3424–3435, DOI: [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450); Borràs, C. et al. *Organometallics* **2015**, *34*, 5321–5334, DOI: [`10.1021/acs.organomet.5b00790`](https://doi.org/10.1021/acs.organomet.5b00790);
-  - **v0.10.6**: Ni (stretch): Singh, S.; Sunoj, R. B. *J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284); Zhang, C.-S. et al. *Chem. Sci.* **2022**, *13*, 3728–3739, DOI: [`10.1039/d1sc05605k`](https://doi.org/10.1039/d1sc05605k).
+  - **v0.10.4**: charged-species support, a release of its own with no case study;
+  - **v0.10.5**: Ir: Faiges, J. et al. *Organometallics* **2021**, *40*, 3424–3435, DOI: [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450); Borràs, C. et al. *Organometallics* **2015**, *34*, 5321–5334, DOI: [`10.1021/acs.organomet.5b00790`](https://doi.org/10.1021/acs.organomet.5b00790);
+  - **v0.10.6**: Pd: Melvin, P. R. et al. *Organometallics* **2017**, *36*, 3664–3675, DOI: [`10.1021/acs.organomet.7b00642`](https://doi.org/10.1021/acs.organomet.7b00642); and, as a reference only, with no data taken from it, Kim, S.-T.; Kim, S.; Baik, M.-H. *Chem. Sci.* **2020**, *11*, 1017–1025, DOI: [`10.1039/c9sc03095f`](https://doi.org/10.1039/c9sc03095f);
+  - **v0.10.7**: NHC, a possible second case (an ion-cluster transition state with charged follow-on steps), after v0.10.4 lands charged species: Yu, Y. et al. *J. Phys. Chem. A* **2025**, *129*, 10507–10515, DOI: [`10.1021/acs.jpca.5c06433`](https://doi.org/10.1021/acs.jpca.5c06433);
+  - **v0.10.8**: Ni (stretch): Singh, S.; Sunoj, R. B. *J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284); Zhang, C.-S. et al. *Chem. Sci.* **2022**, *13*, 3728–3739, DOI: [`10.1039/d1sc05605k`](https://doi.org/10.1039/d1sc05605k);
+  - **v0.10.9**: Rh: Mustard, T. J. L.; Wender, P. A.; Cheong, P. H.-Y. *ACS Catal.* **2015**, *5*, 1758–1763, DOI: [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e).
 - **v0.11.0**: TS validation with human verdicts (option C; TJ Q-P4, Q-C1…Q-C8). An automatic first pass checks each TS's geometry, its one imaginary mode and what that mode moves, and its bond-distance changes. TJ confirms or rejects on a review page or by the CLI, and TJ's verdict wins, with both recorded. One reaction step per case. Confirmed TSs set that case's rules (an envelope from verdicts), which are advisory until 3 are confirmed and then gate, with a human override. The global gate stays. Screening TSs are reviewed when flagged, plus a 5% sample. v0.10.0's Phase 3 page already carries a confirm/reject line per gated TS (Q-C8).
+- TS-finding tools from the sister project Eta-TSOpt; eta imports them when ready.
 - **CREST**: CREST opt-in TS sampler in v0.10.0; CREST as a general fallback for all molecules (TJ Q-R2) in a later release.
```

Source lines of the copied citations in `README.md` at `d3df4ca` (the Roadmap block was edited by a
script that moved each line's text, not retyped):

```
706:   - **v0.10.2**: NHC: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437–8446, DOI: [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); Yu, Y. et al. *J. Phys. Chem. A* **2025**, *129*, 10507–10515, DOI: [`10.1021/acs.jpca.5c06433`](https://doi.org/10.1021/acs.jpca.5c06433);
707:   - **v0.10.3**: Ru: Peschek, N.; Wannowius, K.-J.; Plenio, H. *ACS Catal.* **2019**, *9*, 951–959, DOI: [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445); Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720–732, DOI: [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336);
708:   - **v0.10.4**: Pd, where charged-species support lands: Melvin, P. R. et al. *Organometallics* **2017**, *36*, 3664–3675, DOI: [`10.1021/acs.organomet.7b00642`](https://doi.org/10.1021/acs.organomet.7b00642); and, as a reference only, with no data taken from it, Kim, S.-T.; Kim, S.; Baik, M.-H. *Chem. Sci.* **2020**, *11*, 1017–1025, DOI: [`10.1039/c9sc03095f`](https://doi.org/10.1039/c9sc03095f);
709:   - **v0.10.5**: Rh/Ir: Faiges, J. et al. *Organometallics* **2021**, *40*, 3424–3435, DOI: [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450); Borràs, C. et al. *Organometallics* **2015**, *34*, 5321–5334, DOI: [`10.1021/acs.organomet.5b00790`](https://doi.org/10.1021/acs.organomet.5b00790);
710:   - **v0.10.6**: Ni (stretch): Singh, S.; Sunoj, R. B. *J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI: [`10.1021/acs.jpca.9b04284`](https://doi.org/10.1021/acs.jpca.9b04284); Zhang, C.-S. et al. *Chem. Sci.* **2022**, *13*, 3728–3739, DOI: [`10.1039/d1sc05605k`](https://doi.org/10.1039/d1sc05605k).
728: - **The conserved-core transition-state model and `nMap`.** Mustard, T. J. L.; Wender, P. A.;
729:   Cheong, P. H.-Y. *ACS Catal.* **2015**, *5*, 1758–1763. DOI:
730:   [`10.1021/cs501828e`](https://doi.org/10.1021/cs501828e). The geometry of the bond-forming and
```

The Falcone citation is the one v0.10.1's README Case studies and References hold; Fu…Chi is the
slice's own quoted string, equal to the README References entry's journal data. Every copied line
holds a DOI. `### References` holds Wang 2020 and Fu 2014 (checked by the proof script).

## 3. DISCREPANCIES, SOURCES.md, polish notes (requirement 3)

No v0.10.2 register existed; `docs/prd/v0.10.2/DISCREPANCIES.md` is new (DV-01…DV-09, built from the
mission SPEC and the slice records).

```diff
diff --git a/tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md b/tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md
index 27a8972..f8aba6f 100644
--- a/tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md
+++ b/tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md
@@ -82,3 +82,6 @@ second extraction's four XYZ files equal the pinned sha256s byte for byte.
 
-Every row of `case.yaml` is `unconfirmed` until the person's transcription review.
+The person's transcription review confirmed the rows on 2026-12-05 (item `E1`): the twelve literature
+and check rows of `case.yaml` (L1, L2, L3rr, L3ss, C1, C2, L4, L5, L6, L6p, L7, L8) each record
+`status: confirmed`, `confirmed_on: '2026-12-05'`, `confirmation_ref: E1`. L2 stays a
+`known_mismatch` and never gates.
```

The statement was read from `case.yaml`: 12 `status: confirmed` blocks, `confirmation_ref: E1`,
`confirmed_on: '2026-12-05'`.

Polish notes for the lead (v0.11.0 list; no file changed for them):

1. `tests/e2e/case_ts_review.py` gives no distances and no `start_vs_end` for a failed TS unit,
   although the store holds its geometry (`failed_rows`).
2. Its `not_run` branch (same function) has no test.
3. New, DV-08: the header comment of `case.yaml` (line 6) still says every row is unconfirmed. Not
   changed: outside the touches, and the file's sha256 is pinned in the acceptance record.

## 4. Tutorial (requirement 4)

```diff
diff --git a/docs/tutorials/nhc-michael-wang2020.md b/docs/tutorials/nhc-michael-wang2020.md
index c5a9bff..e925c21 100644
--- a/docs/tutorials/nhc-michael-wang2020.md
+++ b/docs/tutorials/nhc-michael-wang2020.md
@@ -212,3 +212,3 @@ literature value; until then `case compare` reports it with the code `unconfirme
 | `K3` | UMA ΔG‡ (1 M), `M4` + `R2` to TS5RR | 5.29, derived, 1 M |
-| `K4` | GFN2-xTB/ALPB single-point ΔΔE, TS5SS minus TS5RR | 5.34, derived ΔΔG‡ |
+| `K4` | ΔΔG‡, TS5SS minus TS5RR: GFN2-xTB ALPB(toluene) single-point energy plus UMA's quasi-RRHO free-energy correction (Grimme 2012), on the UMA structures | 5.34, derived ΔΔG‡ |
 
@@ -234,4 +234,12 @@ gates on the experiment.
 
-`plans/gfn2.plan.yaml` is not part of this tutorial. Its rows are reported only, and its
-transition-state searches are expected not to converge on structures of this size.
+`plans/gfn2.plan.yaml` is not part of this tutorial. Its rows are reported only. They were
+expected to read `missing`, and the v0.10.2 release's run
+([record](../prd/v0.10.2/ACCEPTANCE_RESULT.json)) gave:
+
+- TS5RR **converged**, with one imaginary mode at -109.03 cm⁻¹ and H86 on O69, the paper's
+  protonation (UMA's relaxed pair holds H86 on N85);
+- TS5SS is `missing`: its search ended `seed:ts_search_failed:max_steps`;
+- `K1g`, the GFN2 ΔΔG‡, is therefore `missing`;
+- `K3g`, the GFN2 ΔG‡ from `M4` + `R2` to TS5RR, is -1.90 kcal/mol (quasi-RRHO, Grimme 2012),
+  reported.
```

`grep -n 'ΔE\|ΔΔE\|delta E\|ddE\|dE'` on the tutorial after the edit, with rulings:

| Hit | Text | Ruling |
|---|---|---|
| line 196 | ΔΔE‡ = -1.06 at the printed geometries | electronic (`PM.json` `ddE_ss_vs_rr_kcal_mol` -1.0611) |
| line 215 | ΔE‡, derived from the SI | electronic (L7) |
| line 216 | -11.89, ΔΔE‡ = 4.35; UMA -9.46 and -1.06 | electronic (L7, L5; `PM.json` `dE_dagger_kcal_mol` -9.4613) |

The one G labelled ΔE was the `K4` row, now fixed.

## 5. Design export (requirement 5)

```
python3 tools/publish_scrub.py export spec/archive/20261204_151755_release_0_10_2/Draft_PRD.md docs/prd/v0.10.2/design/Draft_PRD.md          exit 0 (home_path 1)
python3 tools/publish_scrub.py export spec/archive/20261204_151755_release_0_10_2/RedTeam_Report.md docs/prd/v0.10.2/design/RedTeam_Report.md  exit 0
grep -o '\.pdf\b' docs/prd/v0.10.2/design/*.md | wc -l    2
python3 tools/publish_scrub.py                            exit 0, 0 violations
python3 tools/publish_scrub.py --range 85d17d4..HEAD check  exit 0, 0 violations
```

Both `.pdf` hits are the Draft PRD's own text of the sweep pattern (lines 499 and 619), not a file
name, so nothing was replaced. PDF file names: 0.

One edit after export (`Draft_PRD.md` line 307): the Crossref licence policy DOI was reworded to
`(Crossref prefix 10.15223, policy-029, -037 and -045)`. `test_references` read it as a cited DOI;
it is not a paper, so it was not added to README References. The reference and identity tests passed
after the export.

## 6. Suites and E2E skips (requirement 6)

```
python3 <home>/.openrig/specs/eta-rxncat-hacf/bin/hacf-host.py job run --job <job> --rig eta-rxncat-hacf --ram-mb 4096 -- bash -c '<cpu hostcheck> || exit 3; cd <repo> && <command>'
```

| Job | Commit | Command | Job exit | Result |
|---|---|---|---|---|
| v0102-s03-suite (08:09-08:33Z) | `03fd6ac` | `uv run --no-sync pytest -q -p no:cacheprovider -rs`, numpy 2.4.6 | 1 | 1 failed, 5202 passed, 1 skipped |
| v0102-s03-suite-none (08:33-08:44Z) | `03fd6ac` | no-extras venv, numpy 2.5.5 | 1 | 1 failed, 5199 passed, 4 skipped |
| v0102-s03-suite (08:45-09:11Z) | `276f764` | as above | 0 | 5203 passed, 1 skipped, 256 deselected |
| v0102-s03-suite-none (09:11-09:23Z) | `276f764` | as above | 0 | 5200 passed, 4 skipped, 256 deselected |

Each pytest ran under `timeout 3000`; every host check was ok (MemAvailable at least 14447 MB); no
submit returned 75 or 3. The first run's failure was
`test_dump_stability.py::test_the_record_files_are_all_there` (counts without the five promoted
records).

Static gates on the verdict tree: `ruff check .` 0; format oracle 0 (1374 files); `mypy` 0
(112 files).

E2E skips from slice 02's record: `engines.uma.junit` 1 test, 0 skips. GFN2 ran by command.
