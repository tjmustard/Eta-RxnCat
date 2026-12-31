# Case studies: the literature-value policy

A catalyst-family case study is a directory of data: a manifest (`case.yaml`, schema 1), its
structures, its run plans, a `SOURCES.md` and a tutorial. `eta-rxncat case check CASE` verifies the
manifest offline; `eta-rxncat case compare CASE SUMMARY_JSON... --out DIR` puts eta's values from
`summary.json` beside the literature's. This page is the rule every case follows.

## Classes of value

Every number from a paper is a `LiteratureValue` with one of three classes, and no other:

- **`reported`**: a computed value the paper prints.
- **`derived`**: a value recomputed from printed numbers through the closed formula set below. It has
  no quote and no transcription of its own: its inputs have them.
- **`experimental`**: a measured value the paper prints.

No value comes from memory, or from a paper outside the manifest's `citations`. Every citation's DOI
is listed in the README `### References` section.

Printed numbers are kept as strings with their printed digits (`"21.9"`, `"-11.660"`). A YAML number
there is refused. A tolerance is never typed: it is half the last digit of the printed string.

## Formulas

`difference` (b − a), `g_sp_plus_corr` (E_sp + (G_opt − E_opt)), `e_opt_from_g` (G_opt − G_corr),
`hartree_to_kcal_mol`, `kj_mol_to_kcal_mol`, `standard_state_shift` (Δn·RT ln(c·RT/p); Δn is moles of
products minus moles of reactants; added going from 1 atm to 1 M, subtracted going back) and
`er_to_ddg` (RT ln(major/minor), only with a temperature the paper prints). Derivations nest; only the
outermost result is in the row's unit.

## Transcription

Every structure file and every printed value (each SI energy, each `reported` or `experimental`
value) is transcribed twice, independently, with the same column-aware procedure:

1. For each page `P` of the record's page range, `pdftotext -bbox -f P -l P`.
2. Split the page's words at the page mid-x (width / 2) into a left and a right column.
3. In each column, group words into lines by `yMin` (tolerance 2.0 pt); sort a line's words by `xMin`
   and join them with one space.
4. Put the left column's lines before the right column's.
5. Drop footer lines matching `^S\d+$`.
6. Extract with fixed regexes.

Never use `pdftotext -layout`: it interleaves the columns.

A **quote** is the one printed line that holds the number, kept as printed and normalised to NFC. A
quote's sha256 is of its NFC UTF-8 bytes. A number parsed from it reads U+2212 as `-`. A quote must contain the value it supports; where a line
holds two numbers, the value must equal one of them exactly.

**SI text** means a supporting information's prose, its tables beyond the cited rows, and its
figures. None of it is committed.

A value read from a figure (`transcription.method: figure`) needs both transcribers to read the same
raster, and a derived row that cross-checks it.

Each value also carries a `confirmation`. Until the person confirms a transcription it is
`unconfirmed`.

## Third-party data

For v0.10.2 to v0.10.6 the default is the same as the first case: a case commits only coordinates and
the cited printed values. Each family's `SOURCES.md` records its licence facts (the article's line and
where it is printed, and the SI's, or that none is stated). Never commit a PDF, SI text or a PDF file
name.

A case is an **external-SI case**, its source kept out of git, when the source's licence does not
allow redistribution or when TJ decides to keep it out (v0.10.4: NHC; v0.10.6: Ir; v0.10.7: CPA).
CPA's article is CC BY 3.0 and its SI states no licence of its own; TJ
decided on 2026-12-14 to keep its structures out. Ir is one because two records give its SI's
coordinate file different licences, and TJ decided to keep the structures out; its `SOURCES.md` states both.
Neither its coordinates nor any geometry derived from them are committed: not the structure files,
not a graph that holds them, not a fixture, a candidate or a review bundle that holds a geometry
optimised from them. The case directory holds `si.sha256` instead, a `sha256sum` manifest of the
files that live outside (`<sha256>  <path relative to the case directory>`), and the files sit in
`$ETA_RXNCAT_SI_DIR/<case directory name>/<same relative path>`, so `case.yaml` and the plans keep
their relative paths. One resolver (`eta_rxncat.casestudy.si`) reads every such file and refuses a
missing or altered one by name. A graph that holds coordinates is rebuilt from a committed
coordinate-free skeleton and the supplied files (`tests/e2e/build_case_graph.py`). Every test that
reads the case skips with a named reason when the SI is not supplied (`tests/si_data.py`), and
`tools/publish_scrub.py` refuses a tracked file that a `si.sha256` lists, or a copy of one under
another name. When two records give one file different licences, the person decides for that case,
and its `SOURCES.md` states both.

A test or a tutorial that only needs a structure of some kind, and does not reproduce a paper, uses one
that eta builds, with its record (ADR-0112, `tests/e2e/data/structures/`). A structure whose source does
not allow sharing is replaced by one that eta builds, or is read from the user's copy as above.

## A printed value that does not reproduce

A printed value that its own printed inputs do not reproduce stays `reported`. It gets a derived check
row (`check_only_bool`, `checks_id`) and the status `known_mismatch`, with `recomputed_value` equal to
the check row's value and the person's confirmation. It never gates. `case check` refuses a mismatch
that is not declared (`check_mismatch`), a declaration without that check row and confirmation
(`known_mismatch_unconfirmed`), and a declaration whose check in fact agrees (`check_mismatch`).

## Gates

A comparison gates only if all of the following hold:

- its literature value is `reported` or `derived`, never `experimental`;
- it was not read from a figure and is not a `known_mismatch`;
- it is a UMA comparison: neither the plan nor the level the selector reads is a GFN2 one;
- it rests on a committed basis (a JSON file with `values_kcal_mol` keyed by comparison id, recorded
  with its sha256);
- a `window` gate bounds **eta's value**, with a margin of at least 1.0 kcal/mol, and every basis
  value lies inside the window by at least the margin;
- a `sign` gate has no window or margin, and every basis value is non-zero with the literature
  value's sign.

An unconfirmed value is never gated: `case compare` reports it with `unconfirmed_not_gated`. A gated
value that is missing from the summaries is a fail.

A window means **UMA reproducibility at the paper's structures**. It is not agreement with the paper:
the delta to the literature value is always shown beside it. A window is set from measured values by
a written rule, approved by the person, and never tuned to make a run pass.

Experimental values and GFN2 values are reported, never gated.

## Citing

Every case DOI is in the README `### References` and in the tutorial, and the case page and
`case_comparison.json` cite it again. Every ΔG, ΔG‡ or ΔΔG‡ also cites Grimme, S. *Chem. Eur. J.*
**2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497),
for the quasi-RRHO free energy. A paper's methods are named as the paper's methods.

## What needs a schema bump

`case.yaml` schema 1 is closed. Boltzmann averages over conformers, any new formula or selector kind,
and a seventh catalyst family each need a new schema version. The six families are
`organocatalysis`, `nhc`, `ru`, `pd`, `rh_ir` and `ni`.

Schema 2 (v0.10.5) adds one value, `benchmark`: a label for a benchmark end-to-end case such as the
charged S_N2, not a catalyst family. Schema 1 is unchanged: it keeps the six families and refuses
`benchmark`.
