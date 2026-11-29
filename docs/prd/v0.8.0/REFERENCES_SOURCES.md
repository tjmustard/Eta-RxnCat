# README References: source record for each entry

Year policy (lead ruling, 2026-11-29): each year is the print year of the issue the volume belongs to, taken from Crossref `published-print`; online dates are not used.

Scope: the `### References` block of `README.md` (41 entries). Checked on 2026-11-29 against the
Crossref REST API (`api.crossref.org/works/<DOI>`), the arXiv API (`export.arxiv.org/api/query`),
and the project citation pages named below. The README layout and the "Used for" lines are unchanged.

## Method

- Each field written into the README comes from a fetched record. Nothing is filled from memory.
- Candidate DOIs and arXiv IDs were proposed from the literature and used only as lookup keys. A
  candidate was taken only when the fetched record's title and authors matched what the README
  entry names. Where the README gave no author or title, the match is on the method or paper the
  entry names, and the record's own authors and title are what the README now shows.
- Years are print years: Crossref `published-print`, per the year policy above. Crossref's `issued`
  date is often the online date and is not used where a print date exists. Of the 44 DOIs in the
  README, only M06-2X (2007 online, 2008 print) and 3Dmol.js (2014 online, 2015 print) differed from
  the README's year; both are now print years. The three Kozuch-group entries already show print years.
- Crossref records that carry an article number instead of a page range are written as the article
  number, and the README shows that as the page field.
- Lists of more than six authors are shortened to the first author followed by "et al." (MACE-MP-0,
  UMA, OMol25, eSEN, PySCF, Sun et al.). The full list is in the record, given by its URL.
- Completeness rule (TJ's choice "Cite Zenodo/arXiv IDs (Recommended)", advisor relay on row
  qitem-20261129030222-c56e1456ac6450f2; lead ruling (a)): `tests/unit/test_references.py` accepts an
  entry that has (1) a DOI, (2) an arXiv id written `arXiv:<id>` with its `https://arxiv.org/abs/<id>`
  link, (3) a database or software entry with no DOI, given by an https URL plus a version or date, or
  (4) the literal `(to check)`. An arXiv entry without a linked id fails.
- Preprint and database entries: `preprint/database: cited by arXiv id/URL per TJ; no journal or DOI`.
  These rows are complete under form 2 or 3, so no journal or DOI is invented for them.

## Summary

| Status | Count | Entries |
|---|---|---|
| Confirmed in full (were `(to check)`, now complete) | 33 | rows 1–5, 7, 10, 12–19, 21–33, 37–41 |
| Preprint or database, cited by arXiv id/URL per TJ; no journal or DOI | 5 | rows 6, 8, 9, 11, 20 |
| Still `(to check)` | 0 | none |
| Already complete, not edited (checked against Crossref) | 3 | rows 34–36 |

Entries still carrying a mark: 0. The README legend line ("A detail not yet confirmed ... is marked `(to check)`") is not an entry.

## Rows

| # | Entry (short name) | Status | Fields confirmed from the record | Source URL fetched | Date |
|---|---|---|---|---|---|
| 1 | Core model (Mustard, Wender, Cheong 2015) | Full | Title; authors, journal, volume, pages, year, DOI confirmed | https://api.crossref.org/works/10.1021/cs501828e | 2026-11-29 |
| 2 | GFN2-xTB | Full | Authors, title, J. Chem. Theory Comput. 2019, 15, 1652–1671, DOI | https://api.crossref.org/works/10.1021/acs.jctc.8b01176 | 2026-11-29 |
| 3 | xtb program package | Full | Software citation named by the xtb README ("for the xtb software"); authors, title, J. Phys. Chem. A 2025, 129, 2667–2682, DOI | https://raw.githubusercontent.com/grimme-lab/xtb/main/README.md ; https://api.crossref.org/works/10.1021/acs.jpca.4c08263 | 2026-11-29 |
| 4 | ALPB implicit solvation | Full | Authors, title, J. Chem. Theory Comput. 2021, 17, 4250–4261, DOI | https://api.crossref.org/works/10.1021/acs.jctc.1c00471 | 2026-11-29 |
| 5 | MACE architecture | Full | Authors, title, Adv. Neural Inf. Process. Syst. 35 (2022), 11423–11436, DOI | https://api.crossref.org/works/10.52202/068431-0830 | 2026-11-29 |
| 6 | MACE-MP-0 foundation model | Full | Authors (first author et al.), title, arXiv:2401.00096, year 2023 (the record's published date, 2023-12-29; the ID prefix is 2401). preprint/database: cited by arXiv id/URL per TJ; no journal or DOI | https://export.arxiv.org/api/query?id_list=2401.00096 | 2026-11-29 |
| 7 | UMA models | Full | Title; NeurIPS 2025 proceedings (Adv. Neural Inf. Process. Syst. 38), pages 143528–143564, DOI. Authors shortened to first author et al. (18 listed in the record) | https://api.crossref.org/works/10.52202/085713-4310 | 2026-11-29 |
| 8 | OMol25 dataset | Full | Authors (Levine, D. S. et al.), title, arXiv:2505.08762, year 2025. preprint/database: cited by arXiv id/URL per TJ; no journal or DOI | https://export.arxiv.org/api/query?id_list=2505.08762 | 2026-11-29 |
| 9 | eSEN | Full | Authors (Fu, X. et al.), title, arXiv:2502.12147, year 2025. preprint/database: cited by arXiv id/URL per TJ; no journal or DOI | https://export.arxiv.org/api/query?id_list=2502.12147 | 2026-11-29 |
| 10 | PySCF | Full | Title; J. Chem. Phys. 2020, 153, article 024109; DOI (authors shortened to Sun, Q. et al.) | https://api.crossref.org/works/10.1063/5.0006074 | 2026-11-29 |
| 11 | GPU4PySCF | Full | Both preprints named by the GPU4PySCF README (arXiv:2407.09700 and arXiv:2404.09452): authors, titles, year 2024 (published dates), arXiv links. preprint/database: cited by arXiv id/URL per TJ; no journal or DOI | https://raw.githubusercontent.com/pyscf/gpu4pyscf/master/README.md ; https://export.arxiv.org/api/query?id_list=2407.09700,2404.09452 | 2026-11-29 |
| 12 | M06-2X density functional | Full | Title, authors, Theor. Chem. Acc. vol. 120, pages 215–241, DOI. Year 2008 is the print year (Crossref `published-print`); Crossref `issued` 2007 is the online date | https://api.crossref.org/works/10.1007/s00214-007-0310-x | 2026-11-29 |
| 13 | 6-31G(d) and 6-31G(d,p) basis sets | Full | Three papers: Hehre 1972 (J. Chem. Phys. 56, 2257), Hariharan & Pople 1973 (Theor. Chim. Acta 28, 213), Francl et al. 1982 (J. Chem. Phys. 77, 3654); titles, authors, pages, DOIs | https://api.crossref.org/works/10.1063/1.1677527 ; .../10.1007/bf00533485 ; .../10.1063/1.444267 | 2026-11-29 |
| 14 | def2 basis sets, ECPs and fitting bases | Full | Three papers: Weigend & Ahlrichs 2005 (PCCP 7, 3297); Andrae et al. 1990 (Theor. Chim. Acta 77, 123–141); Weigend 2006 (PCCP 8, 1057); DOIs | https://api.crossref.org/works/10.1039/b508541a ; .../10.1007/bf01114537 ; .../10.1039/b515623h | 2026-11-29 |
| 15 | Density fitting (RI) | Full | Dunlap, Connolly & Sabin 1979 (J. Chem. Phys. 71, 3396–3402), DOI. Fitting basis points to the def2 entry (Weigend 2006) | https://api.crossref.org/works/10.1063/1.438728 | 2026-11-29 |
| 16 | RDKit bond perception and covalent radii | Full | Software citation by Zenodo concept DOI 10.5281/zenodo.591637 (covers all versions), named in the README use line. Title "rdkit/rdkit: 2026_09_3 (Q3 2026) Release" from record 24569577 (published 2026-11-26; creators Landrum, G. et al.). The RDKit README's badge points to Zenodo repo id 10009991, which does not resolve; the concept DOI was found by Zenodo search | https://zenodo.org/api/records?q=RDKit%20Release&size=10 ; https://zenodo.org/api/records/24569577 | 2026-11-29 |
| 17 | SCF internal-stability analysis | Full | Seeger & Pople 1977 (J. Chem. Phys. 66, 3045–3050), title, authors, DOI | https://api.crossref.org/works/10.1063/1.434318 | 2026-11-29 |
| 18 | ddCOSMO solvation | Full | Lipparini, Stamm, Cancès, Maday & Mennucci 2013 (J. Chem. Theory Comput. 9, 3637–3648), DOI | https://api.crossref.org/works/10.1021/ct400280b | 2026-11-29 |
| 19 | C-PCM and IEF-PCM solvation | Full | Barone & Cossi 1998 (J. Phys. Chem. A 102, 1995–2001) for C-PCM; Cancès, Mennucci & Tomasi 1997 (J. Chem. Phys. 107, 3032–3041) for IEF-PCM; DOIs | https://api.crossref.org/works/10.1021/jp9716997 ; .../10.1063/1.474659 | 2026-11-29 |
| 20 | Minnesota Solvent Descriptor Database | Full | Authors (Winget, Dolney, Giesen, Cramer, Truhlar), title, version date July 9, 1999; updated June 6, 2010, May 22, 2021 (DMSO) and January 6, 2026 (water), as stated on the PDF's first page. preprint/database: cited by arXiv id/URL per TJ; no journal or DOI | https://comp.chem.umn.edu/solvation/mnsddb.pdf | 2026-11-29 |
| 21 | UFF force field | Full | Rappe et al. 1992 (J. Am. Chem. Soc. 114, 10024–10035), DOI | https://api.crossref.org/works/10.1021/ja00051a040 | 2026-11-29 |
| 22 | MMFF94 force field | Full | Halgren 1996 (J. Comput. Chem. 17, 490–519), DOI | https://api.crossref.org/works/10.1002/(SICI)1096-987X(199604)17:5/6<490::AID-JCC1>3.0.CO;2-P | 2026-11-29 |
| 23 | 3Dmol.js viewer | Full | Rego & Koes (Bioinformatics 31, 1322–1324), DOI. Year 2015 is the print year (Crossref `published-print`); Crossref `issued` 2014 is the online date | https://api.crossref.org/works/10.1093/bioinformatics/btu829 | 2026-11-29 |
| 24 | geomeTRIC and TRIC coordinates | Full | Wang & Song 2016 (J. Chem. Phys. 144, article 214108), DOI | https://api.crossref.org/works/10.1063/1.4952956 | 2026-11-29 |
| 25 | Banerjee et al. 1985 (P-RFO) | Full | Authors (Banerjee, Adams, Simons, Shepard), title, J. Phys. Chem. 89, 52–57, DOI | https://api.crossref.org/works/10.1021/j100247a015 | 2026-11-29 |
| 26 | Baker 1986 (P-RFO, mode following) | Full | Title, J. Comput. Chem. 7, 385–395, DOI | https://api.crossref.org/works/10.1002/jcc.540070402 | 2026-11-29 |
| 27 | Bofill 1994 (Hessian update) | Full | Title, J. Comput. Chem. 15, 1–11, DOI | https://api.crossref.org/works/10.1002/jcc.540150102 | 2026-11-29 |
| 28 | ETKDG and ETKDGv3 | Full | Riniker & Landrum 2015 (J. Chem. Inf. Model. 55, 2562–2574) and Wang et al. 2020 (60, 2044–2058); DOIs | https://api.crossref.org/works/10.1021/acs.jcim.5b00654 ; .../10.1021/acs.jcim.0c00025 | 2026-11-29 |
| 29 | Horn 1987 (quaternion alignment) | Full | Title, J. Opt. Soc. Am. A 4, 629 (record page), DOI | https://api.crossref.org/works/10.1364/JOSAA.4.000629 | 2026-11-29 |
| 30 | Kabsch superposition | Full | Title, Acta Crystallogr. A 32, 922–923, DOI | https://api.crossref.org/works/10.1107/S0567739476001873 | 2026-11-29 |
| 31 | Grimme 2012 (quasi-RRHO) | Full | Title, Chem. Eur. J. 18, 9955–9964, DOI | https://api.crossref.org/works/10.1002/chem.201200497 | 2026-11-29 |
| 32 | Eckart frame conditions | Full | Eckart 1935 (Phys. Rev. 47, 552–558), title, DOI | https://api.crossref.org/works/10.1103/PhysRev.47.552 | 2026-11-29 |
| 33 | CODATA 2018 | Full | Tiesinga et al. (Rev. Mod. Phys. 93, article 025010), DOI | https://api.crossref.org/works/10.1103/RevModPhys.93.025010 | 2026-11-29 |
| 34 | Kozuch & Shaik 2011 (energetic span) | Unchanged | Already complete. Crossref agrees on DOI, volume and pages. **Print year 2011 (Crossref `published-print`) matches the README; online date 2010-11-10** | https://api.crossref.org/works/10.1021/ar1000956 | 2026-11-29 |
| 35 | Uhe, Kozuch & Shaik 2011 | Unchanged | Already complete. Crossref agrees on DOI, volume and pages. **Print year 2011 (Crossref `published-print`) matches the README; online date 2010-11-12** | https://api.crossref.org/works/10.1002/jcc.21669 | 2026-11-29 |
| 36 | Kozuch & Martin 2011 | Unchanged | Already complete. Crossref agrees on DOI, volume and pages. **Print year 2011 (Crossref `published-print`) matches the README; online date 2011-04-27** | https://api.crossref.org/works/10.1002/cphc.201100137 | 2026-11-29 |
| 37 | Singh & Sunoj 2019 (cross-check) | Full | Volume 123, pages 6701–6710 (year and DOI were already present) | https://api.crossref.org/works/10.1021/acs.jpca.9b04284 | 2026-11-29 |
| 38 | Liu et al. 2013 (test oracle) | Full | Pages 15642–15649 (authors, title, DOI already present and match) | https://api.crossref.org/works/10.1021/ja408437u | 2026-11-29 |
| 39 | Paton et al. 2011 (test oracle) | Full | Pages 10366–10368 (authors, title, DOI already present and match) | https://api.crossref.org/works/10.1002/anie.201103998 | 2026-11-29 |
| 40 | B3LYP functional | Full | Becke 1993 (J. Chem. Phys. 98, 5648–5652), Lee–Yang–Parr 1988 (Phys. Rev. B 37, 785–789), Stephens et al. 1994 (J. Phys. Chem. 98, 11623–11627); DOIs | https://api.crossref.org/works/10.1063/1.464913 ; .../10.1103/PhysRevB.37.785 ; .../10.1021/j100096a001 | 2026-11-29 |
| 41 | ωB97M-V functional (with VV10) | Full | Mardirossian & Head-Gordon 2016 (J. Chem. Phys. 144, article 214110); Vydrov & Van Voorhis 2010 (J. Chem. Phys. 133, article 244103); DOIs | https://api.crossref.org/works/10.1063/1.4952647 ; .../10.1063/1.3521275 | 2026-11-29 |

## For TJ: entries still marked

None left open. Per TJ (2026-11-29), preprints are cited by arXiv id and the Minnesota database by URL and version; neither carries a journal or DOI, so those fields are dropped rather than invented.

Resolved: RDKit (row 16) cites the Zenodo concept DOI 10.5281/zenodo.591637. MACE-MP-0, OMol25, eSEN, GPU4PySCF (rows 6, 8, 9, 11) and the Minnesota database (row 20) each carry the note "preprint/database: cited by arXiv id/URL per TJ; no journal or DOI".

## Year changes (lead ruling, 2026-11-29)

- Row 12, M06-2X: 2007 → 2008 (Theor. Chem. Acc. 120; `published-print` 2008).
- Row 23, 3Dmol.js: 2014 → 2015 (Bioinformatics 31; `published-print` 2015).
- Rows 34–36 (Kozuch & Shaik, Uhe, Kozuch & Martin): unchanged; the README's 2011 already equals `published-print`.
