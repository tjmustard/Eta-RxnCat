# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

**Point releases (from 2027-01-01).** TJ: "We should start implementing point releases so that we're not moving by a zero
point x, we're moving by a zero point x dot y For these minor changes". The test: a change that only fixes or adjusts
something that already exists is a point release (0.x.y); a change that adds something new a user would use or see is the
next 0.x; an internal rewrite with nothing new to use counts as small. It applies going forward: releases already made or
already announced keep their numbers.

## [Unreleased]

## [0.10.7] - 2027-01-01

v0.10.7 gives eta structures of its own for the Diels–Alder and proline cases of two papers, Liu, F.;
Paton, R. S.; Kim, S.; Liang, Y.; Houk, K. N. *J. Am. Chem. Soc.* **2013**, *135*, 15642-15649, DOI
`10.1021/ja408437u` (Tiers 1 to 4) and Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**,
*126*, 13912-13913, DOI `10.1021/ja0464746` (Tier 5), because those papers' supporting files are CC BY-NC
4.0, which eta does not share. The papers stay cited for their printed energies,
barrier references and selectivities. The chiral-phosphoric-acid case (Falcone, B. N.; Grayson, M. N.
*Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI `10.1039/d0ob02458a`) now reads its four structures
from the user's copy of the paper's supporting information. eta made starts for 12 transition states and
11 molecules from SMILES and a committed recipe (`tests/e2e/data/structures/RECIPE.md`, ADR-0112),
searched them, and compared what it found with the old results. **It found 11 of the 12 transition
states, and 10 of the 11 molecules count.** Where an old result and ours can be compared, the numbers
are in Results below: three differ by more than 0.1 kcal/mol, and the other four are within 0.001. No
existing limit, window or tolerance changes; two constants are new. `src/` changes in three places: the
tie in the conformer pairing's `moved_atom`, the transition-state ensemble's pick between members of
near-equal G (ADR-0113) and a noise band in the DFT P-RFO accept test (ADR-0114). Every ΔG, ΔG‡ and ΔΔG‡ is
quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI `10.1002/chem.201200497`. The
release record is [`docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`](docs/prd/v0.10.7/ACCEPTANCE_RESULT.json),
derived from committed files by `tests/e2e/acceptance_record_v0107.py`; the fixtures are
`tests/fixtures/v0.10.7/`.

ADR states at this release's commit (`lore/MAP.md`): ADR-0112 (structures that eta builds or that the
user supplies), ADR-0113 (the near-tie pick) and ADR-0114 (the noise band of the DFT P-RFO accept test)
are CANON.

### Results (`tiers` and `structures` in the record)

Rows per tier and engine, by status. The record gives each row's value, bound and note; a tier has no
verdict word of its own.

| Tier | Engine | pass | fail | reported | not computable | rows |
|---|---|---|---|---|---|---|
| 1 | GFN2-xTB | 6 | 0 | 1 | 0 | 7 |
| 1 | UMA | 6 | 0 | 1 | 0 | 7 |
| 2 | GFN2-xTB | 4 | 0 | 3 | 0 | 7 |
| 2 | UMA | 5 | 0 | 2 | 0 | 7 |
| 3 | GFN2-xTB | 3 | 0 | 3 | 0 | 6 |
| 3 | UMA | 5 | 0 | 1 | 0 | 6 |
| 4 | GFN2-xTB | 4 | 0 | 4 | 0 | 8 |
| 4 | UMA | 6 | 0 | 2 | 0 | 8 |
| 5 | GFN2-xTB | 1 | 0 | 5 | 10 | 16 |
| 5 | UMA | 8 | 2 | 5 | 1 | 16 |

The two UMA rows that read `fail` are `t5.dma_O13_ts_gate` and `t5.dma_gap_negative`. Both read the
node `TS_dma_O`, whose only template is O_13, and O_13 was not found (below); each note reads "not
computable: no_node:TS_dma_O". They fail by decision (TJ, 2026-12-22: "DMA test without gate: FINE"), not
because a gate failed.

Compared with v0.10.0's rows, 88 in all (`changed_rows`): 59 are the same, 18 have a changed value (9
pass, 9 reported), 9 changed status and 2 are those two rows going from pass to fail. Of the 9 that changed
status, 5 went from not computable to pass (the five `t5.wiring_*` rows of Tier 5 on UMA), 2 from not
computable to reported (below), and 2 from
reported to not computable (the two rows that read `TS_dma_O`).

**The energy comparison** (`structures.ts`). Seven of the 12 transition states can be compared with an
old result: the other five are O_13 (not found), `N_14` (our own rotamer), O_Anti_10 and O_Syn_11 (no
stored energy: the old node failed) and TS3a (no barrier in our run). Four are within 0.1 kcal/mol
(`MARK_KCAL_MOL`) of the old result and three are marked:

| TS | Quantity | Ours | Old | Difference (kcal/mol) | Marked |
|---|---|---|---|---|---|
| `TS1a_n` | G (Eh) | −310.5473990 | −310.5473990 | −0.00003 | no |
| `TS1a_x` | G (Eh) | −310.5400653 | −310.5400651 | −0.00010 | no |
| `TS1b_n` | G (Eh) | −349.8466884 | −349.8466882 | −0.00014 | no |
| `TS1b_x` | G (Eh) | −349.8444402 | −349.8444406 | +0.00023 | no |
| `TS4a` | ΔG‡ (1 M), kcal/mol | 11.546 | 14.600 | **−3.054** | yes |
| `N_14_prime` | G (Eh) | −613.1393246 | −613.1485278 | **+5.775** | yes |
| `N_Anti_12` | G (Eh) | −879.1417980 | −879.1484362 | **+4.166** | yes |

`TS4a`'s old value is the one in the v0.5.0 numbers file `t3_ts4a.uma.numbers.json`; the others are
v0.10.0's runs (`t3.uma`, `t4.uma`, `t5.uma`). Three of the seven comparable results moved by 3 to 6 kcal/mol. The search method is the same
as before; only the start's origin differs.

**Newly computed Tier 5 values on UMA (report only, ADR-0047).** v0.10.0 could not compute these two rows.
`t5.proline_gap_reported` is −5.45 kcal/mol against the printed 2.5 (Cheong 2004), with the opposite
sign, and `t5.proline_span_reported` is 31.04 against the printed 22.2. Neither gates anything. Both are
free-energy differences (Grimme 2012).

**Structures** (`structures`): 11 TS records with outcome `found` and one (O_13) with `stop`; 10 molecule
records that count and one, dimethyltetrazine, with outcome `stop` that does not; two grafts for TS1b_n
(GFN2-xTB and UMA), both converged; and O_Anti_10, recovered from a second try (`structures.recovered`).
Each record gives the SMILES, the recipe values, the start, the settings and the result with their
sha256s: `docs/prd/v0.10.7/structures/`.

### TJ's review (2026-12-22, Phase 3)

TJ's answers to the review page, in the mission notes of 2026-12-23 (`missions/release-0.10.7/NOTES.md`):
all 11 gated transition states confirmed; "D2 H-relabel examples: a"; "DMA test without gate: FINE".
The promoted files are `tests/fixtures/v0.10.7/`.

### Expected against actual

- **The searches (slice 04).** Expected: two of the 12 transition states would miss, O_Anti_10 and
  O_Syn_11. Actual: both were found. O_Anti_10 was recovered from a second try that stalled twice (the
  optimizer worker waited inside `relax_constrained_core`), and TJ counted the recovered saddle (2026-12-22). One
  that was not expected to fail, **O_13, was not found** and was dropped (TJ, 2026-12-21: "It likely
  needs DFT level of theory to capture this TS"). Among the molecules, dimethyltetrazine kept an
  imaginary mode through three attempts (UMA's lowest mode is −31.8 cm⁻¹, a methyl twist), so it is a
  flagged exception, and
  our TS3a, which was found on its first try, has no barrier (TJ, 2026-12-22). Sources: slice 04's SPEC and
  proof, and the mission notes.
- **The rows (slices 08 and 09).** `test_t3_tetrazine`'s two UMA TS3a rows, the 10.0 to 24.0 window and the
  ordering TS4a < TS3a, need a TS3a barrier: they are a recorded known fail, "no TS3a barrier:
  dimethyltetrazine is a flagged exception (TJ 12-22)" (TJ, 2026-12-23: "A"). The evidence stays with
  the rows.
- **The old results (slice 06).** Expected: what they proved stays readable as numbers. Actual: 96
  `*.numbers.json` files each name the original file's sha256, and synthetic old-format files made by
  `tests/data/old_format/make_synthetic.py` (invented coordinates, labelled so) keep the loaders tested.
  What is **no longer recomputed**, only compared (slice 06's proof, `proof/01-guard.md`, "4. What is no
  longer recomputed, per release"): v0.9.0's export byte pins and old plan digests, the old-shaped v0.8.0
  tables, v0.6.0's heavy-atom RMSD of the seed against the old fixture, and the byte reserialisation of 14
  old v0.7.0 run records. The 11 hydrogen-relabelling examples are dropped (TJ, 2026-12-22; the proof's
  "5. The 11 relabelling examples" names the coverage each test loses); the rules stay tested on invented
  data, and a real-data relabelling test is on the backlog.
- **The chiral-phosphoric-acid case (slice 02).** Expected: GitHub keeps testing what it tested, except a
  named list. Actual: without the supporting information 57 tests skip, "SI not supplied", listed by test
  id in slice 02's proof (`proof/01-builder.md`, "6. What GitHub no longer checks"); with it none skips.
  To run them, follow [Obtaining the SI](docs/tutorials/cpa-aza-cope.md#obtaining-the-si).
- **The tie-break (slices 07 and 13).** In slice 08's runs the TS1a_n seed and sample 1 were one TS whose
  G differed by about 4e-8 Eh, and GPU noise decided which of them the DFT search started from. Within `G_TIE_WINDOW_HARTREE` = 1e-5 Eh (0.0063
  kcal/mol) a TS ensemble now keeps and refines the lower member index (ADR-0113). Replayed on committed
  records, 235 of 509 distinct merges and 2 of 24 lowest-member picks would change; no committed record is
  re-taken. The same noise made `moved_atom` of an exact duplicate pair differ between the two numpy
  forks (atom 13 on 2.4.6, 8 on 2.5.5); it is now the lowest index within 1e-9 Å of the largest
  displacement, so atom 0 for a duplicate.
- **The DFT P-RFO accept test (slice 14).** Slice 13's first run kept the seed and still failed, after 780 s
  against a 654 s gate: step 2's predicted and actual changes were about 1e-7 Eh, the size of the run-to-run
  noise, so the ratio test decided by noise. On a `pyscf_gpu_cpu` level a step whose predicted and actual
  changes are both under `ENERGY_NOISE_FLOOR_HARTREE` = 5e-6 Eh is now judged by the gradient norm (ADR-0114,
  an exception to ADR-0033). Five runs of the DFT test all kept the seed and passed, with the P-RFO search at
  221 to 227 s. The band changed two decisions, both accepts that the ratio test would have rejected. No run
  had a search that failed, so this is evidence of no harm and not of a rescued search (slice 14's proof,
  `proof/01-guard.md`, "Result in words"). Only the DFT `ts_opt` stage key moves.
- **The structures' origin.** The elements, bonds, atom order and the place of the acid proton were read
  from the papers' structure files by a script that prints no coordinate and no distance; every
  orientation and start distance is a committed round number (`RECIPE.md`). `N_14` is our own rotamer, not
  claimed to be the paper's N-14.

### Stop-and-report events and rulings

- **O_13 not found (2026-12-21).** TJ dropped it from this release's tests; the three Tier 5 plans no longer
  hold `TS_dma_O`.
- **dimethyltetrazine kept an imaginary mode (2026-12-21 and 2026-12-22).** Three attempts did not remove
  it. TJ accepted it as a flagged exception and TS3a was searched.
- **O_Anti_10 stalled twice (2026-12-22).** TJ: count the recovered saddle. The stall, an optimizer worker
  waiting inside `relax_constrained_core`, is on the backlog.
- **The GPU limit (2026-12-22).** Slice 04's searches used 2.60 h against the 2 h limit (0.99 h without the
  two stalls); TJ accepted it afterwards.
- **Three marked differences (2026-12-22).** Slice 04 measured them (above). The release states them
  as measured.
- **`moved_atom` (2026-12-24).** A fix inside slice 07, ruled by the lead, because two numpy forks gave two
  atoms for an exact duplicate.
- **The near-tie pick and the noise band (2026-12-27 and 2026-12-28).** TJ chose to fix both in this release
  ("B" and "A"), as slices 13 and 14.

### Known limits

- **The windows of the 12 transition states keep their old basis** (ADR-0112): the old measurement. A
  window for a new structure would be measured at its own saddle.
- **O_13 is not found,** so Tier 5 has no O-attack DMA transition state: two UMA rows read fail by
  decision, three GFN2-xTB rows and one UMA row are not computable, and the dimethylamine gap cannot be
  compared with the printed −3.7.
- **TS3a has no barrier,** because dimethyltetrazine does not count.
- **The proline pair is report only,** and the proline gap has the opposite sign to the printed value.
- **A return of the removed files.** `tools/publish_scrub.py` with `tests/withdrawn.sha256` refuses a file at
  a path the list holds, whatever its bytes, and a file whose bytes the list holds under any name. It does
  not refuse old contents put back at one of the 26 paths kept with new contents, or old plan bytes under a
  new name, because those bytes are not on the list.
- **The near-tie pick covers TS ensembles only.** The minima ensemble, the other tie sites in
  `conformers/pairing.py` and P-RFO recovery after rejections stay on the backlog.
- **The CPA tests that need a structure skip without the user's copy of the SI** (above).
- **Next:** Pd moves out of v0.10.7 to a later release; its citations stay in the Roadmap.

### Added

- Our structures: `tests/e2e/data/structures/` (the recipe `RECIPE.md` and `recipe.json`, `seeds.py`, the 35
  starts in `starts/` and `starts.sha256`), `tests/e2e/own_structures.py`, `tests/e2e/own_plans.py`, and the
  26 records of `docs/prd/v0.10.7/structures/`.
- `tests/fixtures/v0.10.7/`: Tiers 1 to 5 on both engines, `crest_t5.uma` and the structures' results.
- The release record `docs/prd/v0.10.7/ACCEPTANCE_RESULT.json`, `tests/e2e/acceptance_record_v0107.py` and its
  test (byte equality, golden values, the files it reads and its refusals).
- `tests/data/old_format/` (synthetic old-format files and their script), the 96 `*.numbers.json` files and
  `tests/withdrawn.sha256`; a `si.sha256` for the CPA case.
- `thermo/near_tie.py` (`G_TIE_WINDOW_HARTREE` and the pick) and `optimize/prfo_noise_aware.py`
  (`ENERGY_NOISE_FLOOR_HARTREE`).

### Changed

- **Version 0.10.7** in `pyproject.toml`, `src/eta_rxncat/__init__.py`, `uv.lock` and `tests/unit/test_package.py`.
- A TS ensemble keeps and refines the lower member index within `G_TIE_WINDOW_HARTREE`, at five sites in
  `orchestrator/ts_ensemble.py`, `orchestrator/refine.py` and `review/bundle.py` (ADR-0113).
- On a `pyscf_gpu_cpu` level a P-RFO step inside the noise band is judged by the gradient norm
  (ADR-0114). `optimize/prfo.py` is not edited.
- The tests, inputs, plans and fixtures that held a structure of these papers hold eta's own.

### Fixed

- `moved_atom` of an exact duplicate pair no longer depends on the numpy fork (`conformers/pairing.py`).

### Removed

- **The two structures from Paton, R. S.; Kim, S.; Ross, A. G.; Danishefsky, S. J.; Houk, K. N. *Angew.
  Chem. Int. Ed.* **2011**, *50*, 10366-10368, DOI `10.1002/anie.201103998`, and every geometry computed
  from them.** No licence was found for the paper's supporting information, so TJ decided on 2026-12-14
  to take them out. Gone are `TS_N4.xyz`, `cyclobutenone.xyz`, the v0.5.0 results `t3_n4.uma.json` and
  `t3_n4.xtb.json` (and their candidate copies), the case file `t3_n4_unmapped.yaml` and its end-to-end
  test. The v0.5.0 record keeps its energies, verdicts and sha256s, and nothing v0.5.0 reported changes.
  The N4 case can't be run from this version. The tags v0.5.0 to v0.10.6 still hold the files.
  Since the history rewrite of 2027-01-01 they don't: old releases keep their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids.
- **1,122 candidate files and 161 proof screenshots, removed unopened on 2026-12-20.** Some may
  show structures that can't be shared, and telling which would mean opening them, so TJ decided on
  2026-12-14 to remove them all by name. Gone are the files under `tests/candidate_outputs/` for
  v0.3.0 to v0.10.1, the `cpa-*` candidates of v0.10.4, and the PNGs in the `proof/m12/` folders of
  five v0.7.0 and v0.8.0 slices. What was promoted to `tests/fixtures/` stays. The script for the
  v0.4.0 record lost its `merge` command, which looked up two old commits. As of 2026-12-20 the old
  tags still hold the removed files.
  Since the history rewrite of 2027-01-01 they don't: old releases keep their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids.
- **The structures of the chiral-phosphoric-acid 2-aza-Cope case** (Falcone, B. N.; Grayson, M. N.
  *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI `10.1039/d0ob02458a`), removed on 2026-12-20.
  The paper's supporting information states no licence of its own, and TJ decided on 2026-12-14 to
  keep its structures out. Gone are the four `xyz/` files, the graph that holds them, and 32
  calculated files that hold geometries from them (the two review bundles' `index.html` and
  `run_data.json`, and the ensemble run's `ts_review/` structures and mode files). Energies, records
  and the tutorial stay. To run the case, write the four structures from the SI and build the graph
  (the tutorial's "Obtaining the SI"); without them the CPA tests that need a structure skip. As of
  2026-12-20 the old tags still hold the removed files.
  Since the history rewrite of 2027-01-01 they don't: old releases keep their code but not this test data, and `docs/history-rewrite-2027-01-01.md` translates old commit ids.

### History rewrite

- **On 2027-01-01 the history was rewritten** so that no commit holds a structure from Liu 2013, Cheong 2004,
  Paton 2011 or the chiral-phosphoric-acid paper (Falcone 2021), nor anything calculated from them.
- **main's files didn't change.** The rewrite changed commits, not the files on main.
- **Old releases v0.3.0 to v0.10.6 keep their code but lose that test data**, so their tests fail if they
  are checked out.
- **Old commit ids stop working.** [`docs/history-rewrite-2027-01-01.md`](docs/history-rewrite-2027-01-01.md)
  translates them: every branch and tag, and the commits that files in this repository cite.
- **It is the third rewrite.** The earlier two are described in
  [`docs/history-rewrite-2026-12-08.md`](docs/history-rewrite-2026-12-08.md) and
  [`docs/history-rewrite-2026-12-14.md`](docs/history-rewrite-2026-12-14.md).

### Documentation

- README: Pd, which was planned for v0.10.7, reads "a later release". Liu's and Cheong's References entries now say that
  eta uses their printed energies, barrier references and selectivities, and that the structures are
  eta's own since v0.10.7.
- `docs/licence-inventory.md` has rows for Liu 2013 and Cheong 2004 (no coordinates; the printed numbers
  only), and `docs/case-studies/POLICY.md` says that a test or tutorial that only needs a structure uses
  one that eta builds (ADR-0112).
- The three `SOURCES.md` files of `e2e5`, `e2e8` and `e2e9` and the openconf tutorial say where the
  structures come from now.
- `docs/prd/v0.10.7/`: the release record and the structure records.

## [0.10.6] - 2026-12-14

v0.10.6 adds an iridium case study: four cationic (+1), closed-shell migratory-insertion transition
states from Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M.
*Organometallics* **2021**, *40*, 3424-3435, DOI `10.1021/acs.organomet.1c00450`, run from seeds only
on UMA with one gated value, V1. It also fixes the two things v0.10.5 promised: the TS face check that
refused the correct GFN2 S_N2 saddle, and a dedup pre-filter that skipped no pair. One acceptance rule
changes (ADR-0110) and one distance window changes (ADR-0111). Every ΔG‡ and ΔΔG‡ is quasi-RRHO:
Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI `10.1002/chem.201200497`; no ΔG is compared
with a paper. **The Ir structures are not shipped**: the numbers, the records and the
[tutorial](docs/tutorials/ir-ps-hydrogenation-faiges2021.md) are. The records are
`tests/fixtures/v0.10.6/` and [`docs/prd/v0.10.6/`](docs/prd/v0.10.6/); the Ir acceptance record's
`bundle` entry names a `review/` folder that isn't in this repository, because it holds structures.

ADR states at this release's commit (`lore/MAP.md`): ADR-0107 (the face reference), ADR-0108 (the
exact RMSD bound), ADR-0110 (positive modes) and ADR-0111 (the C–H window) are CANON, approved by TJ
on 2026-12-14. ADR-0109 is SUPERSEDED by ADR-0110.

### Results (`engines.uma.rows` and `engines.gfn2.rows`, kcal/mol)

| Row | Quantity | Eta | Compared with | Whose number | Gate | Verdict |
|---|---|---|---|---|---|---|
| Ir V1 | ΔΔE‡, `L2_R` minus `L2_S` | +3.492 | +4.248 | derived | [2.4, 4.6] | pass |
| Ir V2 | ΔΔE‡, `L1_R` minus `L1_S` | −0.788 | −1.226 | derived | none | reported |
| Ir V3 | V1 − V2 | +4.280 | +5.474 | derived | none | reported |
| S_N2 K1 | UMA ΔE‡, `cpx` to `ts` | 14.202 | 13.61 | printed | sign | pass |
| S_N2 K2 | UMA ΔE‡, `cpx` to `ts` | 14.202 | 13.61 | printed | [10.61, 16.61] | pass |
| S_N2 K1g | GFN2-xTB ΔE‡, `cpx` to `ts` | 10.602 | 13.61 | printed | none | reported |

"Derived" means our subtraction of two electronic energies printed in the Ir paper's supporting
information. The paper prints none of V1, V2 or V3. Its own final free-energy figures are 0.9
kcal/mol for the L2 pair and 0.1 for the L1 pair (article Table 1, p. 3425), both favouring S. The
S_N2 value is Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*,
895-904, DOI `10.1021/jp0031000` (Table 4).

### TJ's review (2026-12-14, Phase 3)

TJ's answer to the review page, word for word: "1 confirm, 2 confirm, 3 confirm, 4 confirm, 5 confirm,
6 confirm; P1 A, P2 A, P3 A". Lines 1 to 6 are Ir `L2_S`, `L2_R`, `L1_S`, `L1_R`, the S_N2 `ts` on
UMA and the S_N2 `ts` on GFN2. Before marking line 4 TJ was shown `L1_R`'s weak points: it is checked
at 0.40, an Ir–H stretch comes within 0.08 of its mode, and its margins are thin.

- P1 A: the new GFN2 S_N2 output is promoted beside v0.10.5's GFN2 fixture, which stays.
- P2 A: the S_N2 UMA candidates are not promoted; v0.10.5's fixtures already cover them.
- P3 A: the Ir numbers only are promoted (no structure and no mode).

30 files went to `tests/fixtures/v0.10.6/` (commit `b862a15`), each equal to its candidate.

This is a separate answer from TJ's visual verdict of 2026-12-13 on an earlier page of the four Ir
modes: "All 4 Ir TSs look great. Even L1_R".

### Expected against actual

- **The face check (slice 01, ADR-0107).** Expected: a declared breaking partner inside the bond
  cutoff no longer counts as a face reference, and no shipped key moves. Actual: built, with the
  partner kept when fewer than two other neighbours remain; 33 shipped plans (NHC included) and 305
  stage keys are byte-equal before and after. **Warning:** a user plan that sets both `expected_face`
  and breaking bonds can change the face's sign and be refused `face_mismatch_pathway`; it must be
  declared again. No shipped plan does this.
- **The dedup pre-filter (slice 02, ADR-0108).** Expected: a filter that skips pairs and is a proof,
  with every merge unchanged. Actual: the principal-moment filter is replaced by an exact lower bound
  on the RMSD from singular values (Mirsky, L. *Q. J. Math.* **1960**, *11*, 50-59, DOI
  `10.1093/qmath/11.1.50`). Share of sampler pairs skipped, v0.10.5's filter → now: **CPA 0 → 57.8 %,
  Ru 0 → 52.9 %, NHC 0 → 38.3 %**. No merge changed and no skipped pair was one the full pairing
  merges. Sampler replay: CPA 4.07 → 1.74 min, Ru 3.32 → 1.2, NHC 4.86 → 2.92
  (`docs/prd/v0.10.6/dedup_exact_bound.md`, with its coverage gaps).
- **The Ir case (slices 03, 04, 06 and 07).** Expected: four transition states, one UMA gate on the
  L2 pair, and V2 and V3 shown without a gate. Actual: each of the four gives one member with exactly
  one imaginary mode and passes its checks; **V1 is +3.492 kcal/mol, inside its 2.4 to 4.6 window,
  against +4.248**. V2 is −0.788 and V3 +4.280.
  - **A correction to our own earlier statement.** During development we called +4.248 kcal/mol the
    paper's value. It isn't. We derived it by subtracting two electronic energies in the paper's
    supporting information. The paper's own final figure for this pair is a free-energy difference of
    0.9 kcal/mol, which lies outside our 2.4 to 4.6 window. The window checks that eta still gives its
    own earlier result.
  - V1 covers one ligand pair, and its window comes from eta's own values.
  - `L1_R` was found on UMA three searches in: the first failed, and two from different starts found
    the same saddle. The shipped start is the paper's geometry with one hydrogen moved by a fixed
    rule. It is checked at 0.40. Its paper geometry has no imaginary mode on UMA, and `L1_S`'s has
    two. Both are exceptions to ADR-0040, by TJ.
  - **The Ir structures aren't shipped,** because two records give the SI's coordinate file different
    licences. To get them: download the SI of DOI `10.1021/acs.organomet.1c00450`, set
    `ETA_RXNCAT_SI_DIR` to a directory of your own, and run the two commands of the tutorial's
    "Obtaining the SI" (`tests/e2e/ir_si_to_xyz.py`, then `tests/e2e/build_case_graph.py`).
  - V2 and V3 are reported and gate nothing. UMA's sign differs between L1 and L2; that is not a
    tested gate, and the paper concludes S for both ligands. Beside V2 stands the paper's 0.1.
- **The S_N2, run again (slice 04).** Expected: the GFN2 barrier that v0.10.5 could not give, and the
  UMA plan unchanged. Actual: the GFN2 `ts` is no longer refused; its ΔE‡ is **10.60 kcal/mol**
  (report only), with one imaginary mode at −432.0 cm⁻¹ and both C–Cl at 2.2111 Å. On a fresh store
  the UMA plan gives 14.202 kcal/mol and −439.2 cm⁻¹, as in v0.10.5.
- **Ru's structures (slice 07)** stay public, and the case's `SOURCES.md` now states both licence
  records for them. The conflict between the records is not settled.

### The rule change: positive modes no longer limit a check value (ADR-0110)

- **Dropped:** the rule that a TS's identity overlap threshold and per-bond floor sit at least 0.03
  above the highest overlap of any mode with a positive frequency. Such modes are still recorded.
- **Why:** TJ's rule of 2026-12-08, to judge a TS by its imaginary mode only, moved into v0.10.6 on
  2026-12-13. Only this part of it is in this release.
- **No value already set and no stored result changed,** and no code, plan digest or stage key.
- **What it costs:** no limit now says that the reaction mode must stand apart from the other modes. At
  `L1_R`'s paper geometry an ordinary vibration would pass `L1_R`'s check.
- **Which geometries set a value:** converged saddles and the paper's geometry, each with exactly one
  imaginary mode. Scan points are left out by a definition written after their numbers were known; TJ
  saw those numbers and kept it, and `L1_R`'s 0.40 depends on it.

### The forming C–H window starts at 1.15 Å (ADR-0111)

- The window for a forming C–H bond is now [1.15, 1.9] Å; it was [1.2, 1.9]. The paper's `L1_R`, with
  its forming C–H at 1.2695 Å, cleared the old bound by less than the 0.10 Å that ADR-0077 asks.
- **What it costs:** a geometry with the H almost on the carbon can now pass the distance check, so the
  mode checks must catch it.
- No plan digest, stage key or stored verdict changed. The `[0.10.0]` entry keeps 1.2, which was right
  for that release.

### C–N and C–O windows

TJ confirmed [1.55, 2.55] Å for both on 2026-12-14, by approving ADR-0077. The values don't change.

### Stop-and-report events and rulings

- **`L1_R`'s first search failed (2026-12-12),** losing the reaction mode. TJ: try it properly. A
  second attempt, with its pass rule written first, found the saddle on 2026-12-13.
- **No valid check value for `L1_R` (2026-12-13).** The old rule's two limits left no usable number. TJ
  first chose to report it without a gate, then the same day moved the 12-08 rule into v0.10.6
  (ADR-0110).
- **A test double in the scheduler tests (2026-12-13).** The lead ruled that it may take and ignore the
  new argument; no pin, value or assertion changed.
- **Slice 03's audit failed (2026-12-13)** on three statements about the paper: that it reports opposite
  hands for L1 and L2, the olefin's substitution, and derived values presented as the paper's. The text
  was rewritten and audited again.
- **Two licence records for the Ir SI (2026-12-13).** TJ: keep the structures out. The unpushed history
  was rewritten on 2026-12-14 so that no commit holds them
  ([old shas to new](docs/history-rewrite-2026-12-14.md)); nothing had been published.
- **The paper's `L1_R` and the C–H window (2026-12-13).** TJ chose a window from 1.15 Å over an
  exception for one structure.
- **`L1_R`'s start could not ship (2026-12-13),** because eta had made it. TJ: a start made from the
  paper's geometry by a fixed rule. It passed on the first try (2026-12-14).

### Known limits

- **Planar centres (R-7, accepted by TJ 2026-12-13).** With the breaking partner left out, the two
  remaining neighbours of a planar centre can lie in a plane with it and the forming partner; the face
  is then refused (`face_undetermined`, `face_mismatch`). No shipped plan or Ir TS has such a centre.
- **The orientation check (R-8, accepted by TJ 2026-12-13)** still reads a leaving atom inside the bond
  cutoff, so a declared centre that holds one can be refused `seed:orientation_ambiguous`. No shipped
  plan declares such a centre.
- **Next:** a study of a better TS acceptance metric, for v0.10.7. It covers the parts of the 12-08
  rule left out of v0.10.6.

### Added

- The case `tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021/` (structures supplied by the user), its
  UMA plan, the converter `tests/e2e/ir_si_to_xyz.py`, an E2E and the
  [iridium tutorial](docs/tutorials/ir-ps-hydrogenation-faiges2021.md).
- An optional `stretch` key in the case graph builder's skeleton, which moves one atom by a fixed rule.
- `conformers.pairing.rmsd_lower_bound`, the exact bound behind the pre-filter.

### Changed

- **Version 0.10.6** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.
- The face descriptor and the frozen atoms leave out a declared breaking partner when at least two other
  neighbours remain (ADR-0107).
- The principal-moment pre-filter and its tolerance are removed; `prefilter_moment_tolerance_rel` is
  still read in old records and no longer written (ADR-0108).
- The forming C–H window in `FORMING_DISTANCE_WINDOWS_ANGSTROM` (ADR-0111).

### Documentation

- README: the status names v0.10.6; a Features section; the Roadmap moves v0.10.6 to Built.
- Both tutorials are current. `docs/case-studies/POLICY.md` names Ir as an external-SI case, and the
  licence inventory's Ir row is corrected.
- `docs/prd/v0.10.6/`: the design documents (`design/`), the dedup report and the two acceptance records.
  The two design documents, the draft PRD and the red-team report, are kept as they were written at
  planning (2026-12-12). Where they differ from this entry, this entry replaces them. Mainly:
  - The draft puts +4.248, −1.226 and +5.474 under "Paper", and the red-team report (H-1) calls the
    windows' values the paper's too. We derived them; the paper prints none of them.
  - The red-team report speaks of the paper's sign reversal between L1 and L2. The paper concludes S for
    both ligands.
  - The draft gives the SI's licence as CC BY 4.0 only. Two records give the SI's coordinate file
    different licences, so the Ir structures aren't shipped.
  - The draft gives V1's window as [1.9, 5.1]. The released window is [2.4, 4.6].
  - Both say that `L1_R` has no transition state, so that V2 and V3 are missing, and give it the others'
    0.45 check value. It was found later: V2 and V3 are reported, and it is checked at 0.40.

## [0.10.5] - 2026-12-11

v0.10.5 adds no catalyst-family case study. It lets charged closed-shell species run end to end, with
open shells still refused; it builds G-E, the signed bond-motion TS check, as an opt-in module; it
proves both on a benchmark case, the gas-phase identity S_N2 Cl⁻ + CH₃Cl at charge −1, gated against
Parthiban, S.; de Oliveira, G.; Martin, J. M. L. *J. Phys. Chem. A* **2001**, *105*, 895-904, DOI
`10.1021/jp0031000` (Table 4, Cl, W1′, 13.61 kcal/mol); and it ships the v0.10.4 dedup follow-ups.
Every ΔG is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
`10.1002/chem.201200497`; no ΔG is compared with the paper. The S_N2 records are
`tests/fixtures/v0.10.5/`. **No released number moves**: no shipped plan, stage key or record
changed.

ADR states at this release's commit (`lore/MAP.md`): ADR-0102 (charged closed-shell scope), ADR-0103
(G-E), ADR-0104 (the mirror check on the pairing), ADR-0105 (the CX₃ rotor) and ADR-0106 (the
principal-moment pre-filter) are CANON, approved by TJ (lore commits `cba62c8` and `d459d60`).

### Results (S_N2, `engines.uma.rows`, kcal/mol)

| Row | Quantity | Eta | Paper | Eta − paper | Gate | Verdict |
|---|---|---|---|---|---|---|
| K1 | UMA ΔE‡, `cpx` to `ts` | 14.202 | 13.61 | +0.592 | sign | pass |
| K2 | UMA ΔE‡, `cpx` to `ts` | 14.202 | 13.61 | +0.592 | [10.61, 16.61] | pass |
| K1g | GFN2-xTB ΔE‡, `cpx` to `ts` | — | 13.61 | — | report only | missing |

ΔE is electronic, with no ZPE, against the paper's bottom-of-the-well barrier (TJ Q-K3, ±3.0
kcal/mol). Eta's UMA and the paper's W1′ are very different methods. The UMA `ts` has one imaginary
mode, −439.2 cm⁻¹, both C–Cl 2.3204 Å, and passes G-E at TJ's marks: signed overlap 0.929 (≥ 0.85),
per-bond scores 0.805 and 0.805 (≥ 0.70), noise band 0.02 (`ts_review/ts_review.json` of the UMA
run). `K1g` is missing because the GFN2 `ts` is refused (the defect under Known issues).

### TJ's Phase 3 (2026-12-10)

TJ answered the review page (relayed verbatim, about 16:24Z): "1 confirm · 2 confirm · P: A · G: A".

- Both S_N2 transition states are confirmed: UMA −439.2 cm⁻¹ and GFN2 −432.0 cm⁻¹, both D₃ₕ.
- P: A: all 38 candidates promoted to `tests/fixtures/v0.10.5/` (the lead's commit `40ac927`, each
  blob equal to its candidate at `30d2fec`).
- G: A: the GFN2 refusal is accepted for v0.10.5 only, as a defect with a committed v0.10.6 fix
  (Known issues).

### Expected against actual

- **Charged closed-shell runs (slice 01, ADR-0102).** Expected: charged closed-shell plans bind and
  run; what is not charge-safe is refused at bind; neutral plans unchanged. Actual: refused at bind
  with closed codes `open_shell_run_not_supported_v0105`, `level_engine_neutral_only` (`mace`,
  `rdkit_ff`), `charged_ts_sampling_not_supported_v0105`,
  `charged_graph_sampling_not_supported_v0105`, `graph_key_charge_conflict` and, for an enumerated
  candidate plan, `charged_run_not_supported_v070` (bind time). `charged_run_not_supported_v080` is
  still readable in old records and no longer raised. A TS template whose fragment has no usable
  anchor now records `seed:no_anchor` and falls through to the next template. All 105 committed plans
  and 76 stage keys of four toy runs are byte-equal before and after (sha256 `68d48e73…`).
- **G-E (slice 02, ADR-0103).** Expected: an opt-in module; no shipped key moves. Actual: built in
  `optimize/prfo_bond_motion.py`; `prfo.py` is unchanged (sha256 `897c4e19…`) and all 102 `ts_opt`
  keys of the 10 shipped plans are byte-equal. The values 0.85 / 0.70 / 0.02 are TJ's marks (S_N2
  page, 2026-12-10 ~03:50Z). The noise band was re-measured on NHC TS5RR at GFN2 (finite-difference
  steps 0.005 and 0.010 Bohr): the largest change in a per-bond score was 0.00159, and 10 × 0.00159 =
  0.0159 ≤ 0.02, so the band holds; it was not raised and went to no ruling. The thresholds are a
  regression guard; the energy check of the S_N2 is the independent test.
- **The S_N2 (slice 03).** Expected: UMA ΔE‡_cent within ±3.0 of 13.61 kcal/mol, the TS passing G-E.
  Actual: 14.202 kcal/mol (+0.592), both gates pass, G-E passes (Results). GFN2 is report only, and
  its `ts` is refused (Known issues); its `cpx` computed. TJ confirmed both saddles.
- **The mirror check on the pairing (slice 04, ADR-0104).** Expected: 0 changed decisions on the
  replayed records. Actual: 0 of 362 (252 g, 110 partner) on the built code, against 22 g changes
  with the guard in the g build (PM-D2); 0 `PairingError` refusals. **The coverage gap, stated: 162
  of 181 stored entries were replayed** (13 have no store, 6 are `perceived_graph` and out of scope),
  and 9 entries' partner decisions are not replayable (TJ's mark-page note, 2026-12-10 ~03:50Z).
  `PairingError` is now a recorded outcome: a refused pair is never merged.
- **The pairing hard cases II and the CX₃ rotor (slice 05, ADR-0105).** Expected: ML6, BINOL, η⁵→η³,
  μ-H and CX₃ verdicts as tabled. Actual: all as computed before the tests, except one: a CF₃ on an
  alkyl chain stays apart at 60°, refused `vdw_contact`. With the three-bond exclusion, an H on the
  β-carbon sits four bonds from an X and under the van der Waals sum even when staggered (MMFF,
  all-anti: F···H 2.60-2.63 Å < 2.70; Cl···H 2.85-2.88 Å < 3.00), so only CX₃–CH₃, CX₃–CN and the
  like can merge. TJ ruled "A: approve + limit note (Rec)" (2026-12-10 ~20:20Z); the limit note is in
  ADR-0105 (`a594a82`). The CX₃ rule is TJ Q-K5 B, against the recommendation: merging 60° CF₃
  rotamers can hide a distinct, lower conformer, because F makes real contacts. The radii are RDKit's
  `GetRvdw`, Bondi-type values: Bondi, A. *J. Phys. Chem.* **1964**, *68*, 441-451, DOI
  `10.1021/j100785a001`. The CX₃ replay: 6 sampler blocks, 71,821 pairs, 40 ensemble merges, 0 CX₃
  candidates, 0 `vdw_contact` refusals, 0 changed merges (no shipped SMILES carries a CX₃, so the rule
  is proven by unit tests). The import ban holds.
- **The pre-filter and the profile (slice 06, ADR-0106).** Expected: merge lists
  byte-identical; shares reported against 10 %, never tuned (TJ Q-K2). Actual: the filter is on at
  0.061 (2 × 0.030616, the largest merged-pair difference measured) with the exact small-moment floor
  W / (1 − √(1 − 0.061))² ≈ 1,042 W, and **it pre-filters 0 pairs on every shipped case** (CPA 0 of
  17,767, Ru 0 of 21,515, NHC 0 of 32,539). Merges and `rmsd_to_seed` are identical before and after.
  The profile put 83 % of the pairing in `_squared_distances`; its bit-identical rewrite (`93f7b08`)
  is the speedup. Shares of job wall time, before → after (the builder's fix-round-2 replay at
  `51cac1e`, `docs/prd/v0.10.5/dedup_prefilter.md`): **CPA 25.9 → 7.1 %, Ru 6.4 → 2.5 %, NHC 14.7 →
  4.4 %**, all below 10 %, from the speedup alone; the audit's own replay read 7.2, 2.5 and 4.5 %.
- **The labile metal-bond declaration (TJ Q-K4 "A: with Pd v0.10.7 (Rec)", 2026-12-10 ~04:20-04:40Z).**
  `[0.10.3]`'s Known issue planned it "with charged-species support, v0.10.5"; it moves to v0.10.7,
  with Pd. The released `[0.10.3]` text is unchanged.
- **The signed reaction vector for breaking bonds.** `[0.10.3]`'s Known issue on it is answered by
  G-E, built and opt-in.

### Stop-and-report events and rulings

- **Slice 03, the GFN2 `ts` refused `seed:face_undetermined`.** The lead ruled option A (2026-12-10
  12:05Z): an accepted, recorded finding for TJ's Phase 3 page, with no `src` fix in v0.10.5. TJ's
  "G: A" (Phase 3) made it a defect with a committed v0.10.6 fix.
- **Slice 03, the case's schema.** The lead ruled `case.yaml` schema 2 for the non-family label
  `benchmark` (2026-12-10 11:26Z); the three shipped cases stay schema 1.
- **Slice 05, the CX₃ chain finding.** TJ "A: approve + limit note (Rec)" (2026-12-10 ~20:20Z).
- **Slice 06, the small-moment floor (two fix rounds).** The audit failed the first floor (10
  amu·Å², the noise itself) and then the second (M r² / 0.061, which missed the first-order term on
  heavy, near-axis atoms). The lead ruled option A for fix round 2, a floor from the first-order bound
  (2026-12-11 01:5xZ), and let the builder replace ADR-0106's "measured bound, not a proof" line
  (2026-12-11 01:56Z); the exact floor passed the third audit. TJ then chose "B: approve + revisit
  item (Rec)" for the floor and the shares (2026-12-11 ~04:45Z).

### Added

- Charged closed-shell plans (ADR-0102): any charge at multiplicity 1 binds and runs, the charge
  reaching every engine. Summary `nodes` rows and RunData `network.nodes[]` carry `charge` and
  `spin_multiplicity` for a node off (0, 1), and leave them out otherwise; the `nodes` CSV gains the
  two columns only when a row has them. `NEUTRAL_ONLY_ENGINES` (`mace`, `rdkit_ff`).
- G-E (ADR-0103), opt-in per TS template with `min_bond_motion_score` (with `breaking_bonds` and the
  overlap threshold): the P-RFO pick and the A2 check read the signed bond-motion vector, and each
  declared bond gets a direction and a per-bond score s·Δr/√2 on A2's unit Cartesian mode, three-state
  against the 0.02 noise band. New reasons `bond_motion_undetermined`, `bond_wrong_direction` and
  `bond_score_below_threshold`; bind codes `bond_motion_without_breaking_bonds` and
  `bond_motion_partial_opt_in`. Records gain `bond_motion` (validation, ensemble member, RunData
  `TSIdentity`), `min_bond_motion_score` and the `signed_bond_motion` pick, each left out when unused.
- The benchmark case `tests/e2e/data/cases/sn2-cl-identity-parthiban2001/` (`case.yaml` schema 2,
  family `benchmark`; `cpx` and `ts` only), its UMA and GFN2 plans, the seed script, an E2E and the
  [charged S_N2 tutorial](docs/tutorials/charged-sn2.md).
- The free-rotor rule covers CF₃ and CCl₃ (ADR-0105, amending ADR-0098 decision 8): the three X leave
  the comparison unless an atom more than three bonds away sits within the van der Waals sum of an X
  (refusal `vdw_contact`); a mixed CX₂Y or CX₂H is not a candidate.
- Pairing hard-case tests (ML6, BINOL atropisomers, η⁵→η³ slip, μ-H bridging, CF₃ on a chain), and an
  import ban: `irmsd` (LGPL-3.0) and `molalignlib` (GPL-3.0) in `FORBIDDEN_IMPORTS` and out of the
  tests, and spyrmsd, rustworkx and networkx never imported by `src/`.
- The principal-moment pre-filter (ADR-0106) at the five merge-deciding sites, with
  `pairs_prefiltered` and `prefilter_moment_tolerance_rel` on a dedup record (left out at 0); never
  at the seed RMSD or the mirror checks.

### Changed

- **Version 0.10.5** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.
- The mirror and degeneracy check runs on the pairing (ADR-0104, TJ Q-D3 B): g is built without the
  guard's singletons, mirror partners with the guard. `PairingError` is caught once in
  `EnsemblePairing`: a refused pair is not the same structure (`pairs_refused`), and a refused mirror
  pairing gives g = 1 with `mirror_outcome: mirror_pairing_refused`. A graph-achiral SMILES species
  records `mirror_method: pairing`. The automorphism table and its cap leave the species path, so a
  SMILES species past `max_automorphisms` no longer fails `dedup_capped`; they remain in thermo.
- The pairing's distance matrix is computed per axis, bit-identical to before; per pair on the
  replays, CPA 49.4 → 13.21 ms, Ru 22.89 → 8.5 ms, NHC 28.51 → 8.39 ms.

### Documentation

- README: the status names v0.10.5; a Features section for v0.10.5; the Roadmap moves v0.10.5 to
  Built, adds the metal-bond declaration to the v0.10.7 Pd item, and lists the backlog lines below.
- `docs/tutorials/charged-sn2.md` and `docs/case-studies/POLICY.md` (schema 2).
- `docs/prd/v0.10.5/`: the design documents (`design/`) and the pre-filter report
  (`dedup_prefilter.md` and `.json`).

### Known issues

- **Defect: the face descriptor near the perception cutoff removed the report-only GFN2 number.**
  `forming_bond_configuration` (`conformers/ts_sampler.py`) reads the TS's own perceived graph. At
  GFN2's saddle both C–Cl are 2.2111 Å, under the 2.23 Å cutoff, so the breaking partner Cl0 is
  perceived as bonded and becomes C1's collinear "other"; the volume is 0 and the `ts` is refused
  `seed:face_undetermined`, although the saddle is right (−432.0 cm⁻¹, confirmed by TJ). The fix is a
  committed v0.10.6 item (exclude a declared breaking-bond partner from the "others", or use the
  template's start graph), with the GFN2 barrier re-run then. The promoted GFN2 fixture records the
  refusal and is expected to fail once the fix lands, which forces a new Phase 3 review. For v0.10.6
  (Ir) planning: a form/break TS with a declared bond near a cutoff may hit it.
- Still refused at bind: open-shell runs, charged sampled TSs, charged graph-species sampling, and
  charged enumeration (the bind-time `charged_run_not_supported_v070`).
- `perceived_graph` species keep mirror g = 1 (ADR-0104).
- G-E's weighting for three-centre steps (Ni) is decided at Ni's planning. The remaining difference to
  TJ's 2026-12-08 rule (one global cutoff with per-TS overrides; dropping the two-sided rule) is for
  v0.11.0.
- **The pre-filter filters nothing on the shipped cases.** TJ (2026-12-11 ~04:45Z): revisit the
  moments pre-filter in v0.10.6, dropping it or tightening W.
- **CX₃ edges (slice 05 audit).** A mixed-halogen CX₄ (CF₃Cl, CCl₃F) is admitted as a CX₃ candidate,
  and ADR-0105's "CX₄ is not a candidate" does not settle it. No test pins a four-bond contact
  refusing (a looser exclusion survives mutation; the Cl chain is untested), and the butyl test's
  docstring says four bonds where the pinned contact is five. Per ADR-0105's limit note, the contact
  test is revisited on the first real CF₃-on-chain case.
- **Species dedup leftovers (slice 04 audit).** `species.py`'s `except DedupCappedError` is
  unreachable and the `run_species` docstring still says a capped species fails `dedup_capped`;
  `ConformerOptions.max_automorphisms` is read by no species code while its docstring says reaching it
  is an error.
- **G-E and charge test gaps (slice 01 and 02 audits).** No test pins `single_point` on a charged TS
  node (the code is right); on the candidate fallback path a unit record can carry
  `min_bond_motion_score` while G-E was not applied, reachable only by a hand-written candidate plan
  that opts in.
- **Backlog:** skip the optimiser for a single-atom species. A lone `[Cl-]` fails geomeTRIC while its
  Hessian, modes and thermo run, which is why the S_N2 case has no separated reactants (TJ's
  mark-page note, 2026-12-10 ~03:50Z).

### Notes

- No `docs/prd/v0.10.5/DISCREPANCIES.md` was opened.

## [0.10.4] - 2026-12-09

v0.10.4 adds no case study. It adds a structure-identity gate, sampled conformer ensembles with their
provenance, and an exact graph-consistent equivalence test for conformer deduplication, and it
measures the Ru, CPA and NHC cases again with ensembles beside their shipped single-conformer values.
Every ΔG, ΔG‡ and ΔΔG‡ below is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
`10.1002/chem.201200497`. CREST and openconf energies are sampling-level provenance and are never a
chemistry result. The ensemble records are `tests/fixtures/v0.10.4/*.uma-ens/` and
`docs/prd/v0.10.4/ensemble/ACCEPTANCE_RESULT.*.json`. **No released number moves**: the released Ru
(v0.10.3), CPA (v0.10.1) and NHC (v0.10.2) values are seeds-only, and the ensemble values are new
numbers beside them.

ADR-0095 (structure identity), ADR-0097 (the CREST pre-optimisation window), ADR-0098 (the dedup
pairing; it supersedes ADR-0096), ADR-0099 (a closed-licence SI is read from outside the repository),
ADR-0100 (the ensemble ee, with the absolute orientation check) and ADR-0101 (an ensemble re-search
follows the start's single negative mode) are CANON. ADR-0100 and ADR-0101 were approved by TJ on
2026-12-09; the lore commit `d3ced80` is the lead's.

### Results (`engines.uma.rows`, kcal/mol)

The re-run column is slice 03's seeds-only run of the same plan at v0.10.4 (identity record: judged
rows identical to the shipped ones). The ensemble rows `K1e`, `K2e` and `K5e` carry the ensemble
values; the seeds-only `K1`, `K2` and `K5` read `plan_run_missing` in the ensemble runs, because the
seeds-only plan is not in those runs, and this is not a failure of the case.

| Row | Quantity | Shipped | v0.10.4 re-run | Ensemble | Gate | Verdict (ensemble) |
|---|---|---|---|---|---|---|
| Ru K1 | ΔΔG‡, TS_cis minus TS_trans | 5.3468 | 5.3829 | 5.6333 | sign | pass |
| Ru K2 | ΔG‡, `int4atrans` to TS_trans | 15.9168 | 15.8800 | 15.5741 | [14.4, 20.0] | pass |
| Ru K5 | ΔΔE‡, TS_cis minus TS_trans | 2.4242 | 2.4243 | 2.4244 | sign | pass |
| CPA K1 | ΔG‡, A-1 to TS-1-major | 27.2681 | 27.2713 | 26.5106 | [21.9, 28.4] | pass |
| CPA K2 | ΔG_r, B-1 minus A-1 | -6.3846 | -6.3844 | -6.3861 | [-10.7, -5.2] | pass |
| NHC K1 | ΔΔG‡, TS5SS minus TS5RR | 3.4759 | 3.5538 | 3.5865 | sign | pass |

**No gated ensemble row fails.** CPA's enantiomeric excess has no row and no gate: the ensemble gives
**28.5 % favouring the major pathway** (ΔΔG‡ +0.347), against 94.2 % seeds-only (the v0.10.1 fixture,
+2.082). Major has four near-degenerate kept members (within 0.36 kcal/mol, about RT ln 4), and minor
is dominated by one member, `crest:7`, 2.40 kcal/mol below minor's seed (weight 0.857). The ensemble
value is released as interim until v0.11.0 (ADR-0101). **One earlier value is withdrawn:** 33.7 %
favouring minor, when major had one member because its ten re-searches all failed `no_reaction_mode`.

Members kept, `lowest_is_seed_bool`, and coverage (CREST conformers, distinct starts, 10 searched,
every ensemble reached `max_research`):

| TS | CREST conformers | distinct starts | kept | `lowest_is_seed_bool` |
|---|---|---|---|---|
| Ru TS_cis | 579 | 65 | 2 | true |
| Ru TS_trans | 758 | 59 | 3 | true |
| CPA TS-1-major | 68 | 16 | 4 | false |
| CPA TS-1-minor | 414 | 119 | 5 | false |
| NHC TS5RR | 524 | 136 | 1 | false |
| NHC TS5SS | 361 | 56 | 1 | false |

The window is 8.7 kcal/mol = 6.72 (the largest GFN-FF to UMA re-ranking measured, TJ Q-I8) + 2.0
(ADR-0097); the measured re-ranking over each case's kept members is 2.99 (Ru), 3.34 (CPA) and 4.77
(NHC) kcal/mol (`docs/prd/v0.10.4/measurements/window_gap.json`). The 8.7 stands until TJ says
otherwise.

### TJ's Phase 3 (2026-12-09)

TJ answered the review page (relayed verbatim):

> 1. Confirm all
> 2. Accept
> 3. NHC accepted; search cap is fine, is it hard coded?; proline accepted; dedup accepted
> 4. B
> 5. Agreed let me know what I need to do here.

- All 16 gated ensemble members are confirmed (CPA major 4, including the four slice 15 recovered; CPA
  minor 5; Ru TS_cis 2; Ru TS_trans 3; NHC 2). No member is scrambled.
- Q-RT3 (four `in_gap` sampler merges, below) is accepted as a rule.
- The open items are accepted as listed (Known issues). **Is the search cap hard coded? No:**
  `max_research` defaults to 10 through `TSEnsembleOptions` (`src/eta_rxncat/mapping/enumerator.py`)
  and a plan can set it.
- Promotion B, all confirmed: the three ensemble runs are promoted to `tests/fixtures/v0.10.4/`
  (commit `6830230`, 104 files, each equal to its candidate). **Slice 03's identity re-run candidates
  were not promoted**: TJ's A, B and C covered the ensemble candidates only. The identity records
  under `docs/prd/v0.10.4/identity/` are numbers.
- ADR-0100 and ADR-0101 are approved (CANON).

### Expected against actual

- **Identity gate (slice 01 and 03).** Expected: the shipped cases' structures pass. Actual: Ru, CPA
  and NHC all pass; CPA's TS members have ν -229.1 and -226.7 cm⁻¹ and no chemistry reason; Ru's
  `int4atrans` is kept and TS_cis's relaxed member forms three ruthenium contacts, recorded not gated
  (Ru0-N25 2.607, Ru0-C33 2.177, Ru0-C40 2.346 Å); NHC's TS5RR carries the declared H move
  [H86, O69, N85]. Ru's GFN2 `int4atrans` is excluded `identity_changed:h_count_differs` (H79 moved
  from N75 to the ruthenium), as v0.10.3 found by eye.
- **Dedup fallback and chunked RMSD (slice 04), superseded within the version.** The heavy-atom
  fallback and the chunked RMSD gave the same results as the unchunked computation with memory
  measured. The pairing (slices 08-11, ADR-0098) replaced the fallback: the exact pairing's threshold
  pair is D = 0.781 Å, the midpoint of 0.536 Å (the largest displacement of a pair that is the same
  structure on NHC) and 1.026 Å (an agostic hydrogen in a rigid frame of about 100 atoms), kept by TJ
  after his free-rotor ruling, and the same-structure end after that rule is 0.507 Å. Slice 08's
  measured B was 0.3063 Å and B_H 0.2487 Å. The rule leaves out the hydrogens of a free methyl, amine
  or silyl rotor with no contact, records every refusal, and makes an agostic methyl a refusal. On the
  stored NHC TS5RR block the count went from 45 (the old rule) to 51 distinct starts.
- **Regression (slice 09).** Expected: no committed result moves. Actual: of the 82 committed run
  records, 22 compared nothing; the 269 recorded merges in 29 TS units still merge; no new merge on
  the 27 `run_data.json` then committed.
- **Dedup before and after on real runs (slice 06).** On the same-pool replay the current code keeps
  more distinct starts than the heavy-only dedup (NHC TS5RR 136 against 113, TS5SS 56 against 50,
  Ru TS_cis 65 against 58, TS_trans 59 against 47). The dedup is a larger share of wall time:
  the replay of the sampler pre-dedup is 6.5 % of the Ru job, 14.9 % of the NHC job and 29.7 % of
  CPA's first job (an upper bound for the in-run share). The scaling line (10 %) is therefore needed
  and is a v0.10.5 item.
- **CPA's pick defect (slice 15, ADR-0101).** Expected: major gains members. Actual: the first
  re-searches all failed `no_reaction_mode`, because the forming-stretch pick scored the near-synchronous
  TS at 0.568 against a 0.60 floor. The re-search now follows the start's single negative mode when
  there is exactly one, on CPA only (`research_initial_mode: single_negative`); all 20 re-searches
  converged with one negative mode. Interim until v0.11.0.
- **The scrambling check (slice 14, ADR-0100).** The face check compares a sign product, so a
  mirror image passes; CPA's two SI seeds share a face. The absolute check at declared centres (CPA
  atoms 5 and 10, NHC atoms 3 and 71) refused no member: every searched start of every pathway has the
  seed's signs, and the smallest |V| is 0.856 Å³ (limit 0.5).
- **Q-RT3, the four `in_gap` sampler merges** (a merge between 0.507 Å and D = 0.781 Å: Ru TS_trans
  once, CPA minor three times, displacements 0.517-0.549 Å, a hydrogen or a bromine). All four
  merged-away starts rank beyond the tenth, so none changed what was searched; TJ accepted it as a rule.
  None of the 40 ensemble merges or 18 minimum merges is in the gap.
- **The old Q-I3 rule on Ru (Q-I3-R).** Its positive-mode margin flagged six excluded TS_cis members,
  one wrong-face saddle at about -495 cm⁻¹ that the face check had already excluded. TJ ruled "B:
  report with a note" (2026-12-08) and replaces the rule in v0.11.0; every other searched Ru member
  (21 of 27) passes 0.40 / 0.32.
- **F-4, the Ru ensemble may be seed-dominated.** Expected: every CREST saddle +4.6-7.2 kcal/mol above
  the seed. Actual: the kept members are +0.09, +1.07 and +1.74 above their seeds and none is below:
  the seed stays the lowest member (`lowest_is_seed_bool` is true), and K1e still moves by 0.29
  because a near-degenerate TS_trans member carries 0.45 of the weight.
- **F-3, openconf's TS sampler.** Expected: usable. Actual: Ru gets one start per TS, NHC fails
  `DedupCappedError`, CPA fails with `ConformerInputError`; CREST is the TS sampler of every ensemble
  plan, and openconf samples the minima (Ru's `int4atrans` 9 to 1, NHC's M4 25 to 5 and R2 13 to 3,
  CPA's minima stay seeds-only).
- **CREST and the memory of a job (T15).** The NHC ensemble job, declared at 7,936 MiB, peaked at
  8,515 MiB (cgroup `memory.peak`): a stop-and-report; the lead ruled UMA jobs run at 9,216 MiB. The CREST
  launch and the E2E availability probe no longer inflate the line's tree peak.
- **Oracle comparison (evidence, not a gate; TJ Q-O1 B).** iRMSD 0.2.0 against eta's pair RMSD on 60
  real pairs: no exit other than 0, and the two agree to within 0.13 Å in every group but one. **Ru
  TS_cis's one kept-kept pair reads 2.80 Å by eta and 2.32 Å by iRMSD (0.48 Å apart). That gap is not
  explained;** both are far above the 0.125 Å threshold, so the verdict (two structures) is the same.
- **CPA major `crest:10` and `crest:34`.** Their electronic energies differ by about 7 x 10⁻⁷ Eh while
  their geometries and ν differ (C0-C1 1.728 and 1.706 Å; -229.3 and -212.3 cm⁻¹). It is not a
  reused stage: the start hashes, `ts_opt` keys and frequency keys all differ
  (`scheduler_run.json`, `ts_units`). The G gap (0.055 kcal/mol) is a thermal-correction difference.
  The electronic energies are not in a committed file.

### User-facing changes of slice 13

- **The NHC case needs a user-supplied SI.** Its article is closed: the SI is read from
  `ETA_RXNCAT_SI_DIR/<case>/` (the tutorial's "Obtaining the SI"), pinned by a committed
  `si.sha256`, and the NHC tests skip without it (ADR-0099). CI and a clean checkout lose NHC's
  coverage by design.
- **The history rewrite of 2026-12-08** removed that SI from the repository's history; the map from
  old to new commits is `docs/history-rewrite-2026-12-08.md`.
- **NHC's v0.10.4 results ship as numbers only**, and the tutorial's NHC table is numeric.
- The roadmap moves the mirror and degeneracy check onto the pairing to v0.10.5, under its own ADR
  (TJ Q-D3 B).

### Added

- An exact graph-consistent pairing of two conformers, `conformers/pairing.py` (v0.10.4 slice 08,
  ADR-0098; wired into every dedup site by the Changed entry below). `PairingGraph.build` refines the atoms of
  a bond graph into parts (element, then neighbour parts) and builds an assignment tree once;
  `pair_rmsd` finds, over deterministic starts, the proper rotation and the graph automorphism that
  give the lowest all-atom RMSD, so no hydrogen of a t-butyl group crosses to another methyl and a
  Cp ring turns as one. It returns the RMSD, the largest single-atom displacement and the moved
  atom; `same_structure` applies the 0.125 A RMSD and the displacement limit, and
  `uncertain_atoms` / `ensemble_guard` make atoms near a perceiver cutoff singleton parts. The
  method is the exact hierarchical node assignment of J. M. Vásquez-Pérez, *J. Chem. Theory
  Comput.* 2026, 22 (12), 6118–6127, DOI 10.1021/acs.jctc.6c00545, written from its published
  pseudocode alone; the proper-rotation fit is Kabsch's, *Acta Cryst. A* 1976, 32, 922–923, DOI
  10.1107/S0567739476001873; the permutation-invariant RMSD it is measured against is that of P.
  Pracht, *J. Chem. Inf. Model.* 2025, 65 (9), 4501–4511, DOI 10.1021/acs.jcim.4c02143. A new
  default-skipped `oracle` marker runs test-only comparisons (spyrmsd, a dev dependency).
- CREST ensembles with provenance (v0.10.4 slice 05). Three options on `TSEnsembleOptions`, all left
  out of a dump while unset: `frozen_drift_max_angstrom` (a CREST start whose frozen atoms moved more
  is refused as `frozen_drift`, before the bond check), `crest_energy_window_kcal_mol` (passed as
  `-ewin`; `CREST_IMPL` is 2, so the CREST cache key moves once) and the recorded, unkeyed
  `crest_window_basis_kcal_mol` / `crest_window_margin_kcal_mol`. CREST's own energy, relative to its
  block's lowest, is kept per sample as `sampling_energy_rel_kcal_mol`; it is never weighted or
  windowed by eta. A plan that asks for the window or the ceiling also records `coverage` and
  `window` per TS ensemble and `pool_size`, `pre_dedup_survivors` and `lowest_is_seed_bool` per
  species, shown on the review page with three ensemble flags (and `value_moved_over_margin` on a
  case row); a failed TS's last frame reaches the export. Three case plans `uma.ens.plan.yaml`,
  mirrored `K..e` comparison rows (`case check` code `mirrored_gate_differs`), an ensemble E2E and
  acceptance-recorder block. A gated row of an unrun `ensemble` plan reads `missing`, not `fail`.
- A structure identity rule, `identity_check` (`orchestrator/topology_audit.py`), built on
  `same_chemistry`. It judges a structure against its SI graph: a SMILES minimum against the SMILES
  graph, a `perceived_graph` minimum against its own bonds, a TS against the perceived bonds of its
  template start, never against the seed's end point. Forming and breaking pairs and metal-heavy
  pairs are set aside (a metal-H pair never is), and an undeclared X-H change fails with a closed
  reason: `h_count_differs`, `h_not_single_parent`, `protected_h_moved` or `heavy_bonds_differ`.
  A declared `[H, X, Y]` move counts H on X or on Y as one state and records where it ended.
- Metal-heavy contacts a structure gained or lost are recorded (`metal_contacts_formed`,
  `metal_contacts_lost`, each `[i, j, d_ref_A, d_found_A]`), never gated. The records also gain
  `identity_reason`, `h_moved` and `h_move`, all left out while empty, on the topology audit
  records, the TS ensemble's seed (`seed_*`) and the RunData topology entries, sample dispositions
  and candidates. `identity.csv` joins the summary tables when a run has any. A failed seed search
  records `last_frame_identity` from its last stored frame, never gated.
- Closed codes `identity_changed:<reason>` and `seed:identity_changed:<reason>`, and the CREST start
  refusal `identity_changed` with its `crest_excluded_identity_changed` count. Every old code stays
  valid, so committed records validate and re-dump unchanged.
- Two fields of a TS template binding, both left out of the dump while empty (so every committed
  `plan_sha256` is unchanged): `breaking_bonds` (TJ Q-I7 A) and `allowed_h_moves` (TJ Q-I1 A),
  `[H, X, Y]` with H an H, X and Y each N, O or S and different, all three declared active atoms.
  The binder refuses each defect with its own closed code (`breaking_bond_*`, `allowed_h_move_*`).
  Both reach the identity rule on every path that judges a TS: the failed-frame record, the seed,
  the CREST starts, the samples and the refined members of a re-optimising `ts_refine` level.
  `breaking_bonds` keys the `ts_opt` stage while non-empty and nothing else reads it: not P-RFO,
  the overlap, the distance window or the in-phase check. `allowed_h_moves` is not keyed.
- `case check` reports `plan_bonds_differ:<structure>` when a plan's TS bonds differ from
  `case.yaml`'s; the shipped seeds-only plans are exempt by name (the CPA mismatch is row DV-01 of
  `docs/prd/v0.10.4/DISCREPANCIES.md`). `CasePlan.role` also takes `superseded`, `gate_rerun` and
  `ensemble`; acceptance and the case tests ignore plans no E2E runs.
- The NHC case's tutorial plan is `plans/uma.gate.plan.yaml`: the shipped plan plus the allowed
  move of H86 between O69 and N85 on TS5RR and TS5SS (TJ's Q-S3 and Q-I1 A). The v0.10.2 plan
  `plans/uma.plan.yaml` is unchanged and kept as the `superseded` plan. The case's dump pin moved
  once, as ruled.
- A non-metal TS graph whose automorphisms with hydrogens pass `max_automorphisms` now deduplicates
  on its heavy atoms, as a metal graph does (TJ Q-I2 A), in the sampler's pre-dedup and in the
  ensemble's seed comparison and merges. The ensemble records it as `dedup_atoms:
  heavy_only_fallback`, left out of the dump otherwise. NHC's TS5RR and TS5SS go from 1,990,656
  automorphisms (a `dedup_capped` stop) to 192. The 0.125 A threshold was calibrated with
  hydrogens, so a heavy-only RMSD merges more; each merge loses at most RT ln 2 (0.41 kcal/mol) of
  Boltzmann weight, and the 0.05 kcal/mol merge flag is unchanged. A graph under the cap, a metal
  graph and a perceived-graph species (still `dedup_capped`) are unchanged. The ADR amending
  ADR-0044 is ADR-0096, superseded within the version by ADR-0098.

### Changed

- **Version 0.10.4** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.
- `min_rmsds` fits its (structure, automorphism) pairs in chunks of at most 256 MiB, keeping the
  running least RMSD, so CPA's 65,536-automorphism pre-dedup no longer needs 10 GiB. The results
  are byte-identical to the unchunked computation (tested on CPA's and Ru's committed geometries);
  no result changes.
- X-H identity always gates a minimum, whatever `topology_policy` says; the metal graph species
  that v0.10.0 kept record-only is now record-only for metal-heavy contacts alone. The main-path
  TS seed, the TS samples, the CREST start check and a re-optimising `ts_refine` level judge
  against the SI graph. The seed-checks path keeps its old `bond_changed:*` codes.
- The CREST start check no longer refuses a start that only lost a metal-heavy contact.
- The identity ADR (ADR-0095) is CANON.
- Conformer deduplication decides with the exact graph-consistent pairing at all five sites (v0.10.4
  slice 09, ADR-0098): the TS sampler's pre-dedup, the TS ensemble, the refinement merge, the
  species dedup and the generate pool's pre-dedup. Each site builds one pairing from its reference
  graph (the perceived bonds with the forming pairs for a TS), counts first (nothing is built below
  two structures), makes uncertain atoms singleton parts, leaves free methyl, amine and silyl
  hydrogens out of the comparison, and merges two structures only when the RMSD is under the site's
  threshold and no atom moved 0.781 A or more (`DISPLACEMENT_MAX_ANGSTROM`; `in_gap` is a merge
  over 0.507 A, `DISPLACEMENT_SAME_END_ANGSTROM`). A start the old table merged because its best
  permutation swapped a guard-uncertain atom is now kept; an OH rotamer is kept apart, a methyl
  turned 60 degrees merges. ADR-0096's heavy-atom fallback is gone: the conformer dedup builds no
  automorphism table, so `dedup_capped` no longer stops a TS ensemble and `rmsd_heavy_atom_only`,
  `dedup_basis` and `automorphism_count` are no longer written there (the mirror and degeneracy
  check and thermo keep the table and the cap). A species pool of two or more members keys its
  `conformer_search` stage with `dedup.rule: 2`; one-member and seeds-only keys are unchanged.
  Records gain, omitted while absent: `dedup_atoms: pairing`, `dedup_pairing` and `sampler_dedup`
  on a TS ensemble, per-merge displacement, moved atom, margin and `in_gap_bool`, and the CREST
  `crest_block_key`. A species record also carries `pool_dedup`, `dedup_run` and
  `dedup_after_push_run` when a dedup compared two or more structures, and every `dedup_pairing`
  gains `starts`, `iterations_total` and `iterations_max` (ADR-0098, decision 7). The toy-plan
  byte-equality snapshots move by exactly the keys and fields this names
  (`docs/prd/v0.10.4/dedup_regression/pin_diff.tsv`, `pin_diff_fix1.tsv`).
- No committed result moves (`docs/prd/v0.10.4/dedup_regression.md`, nothing re-run). Of the 82
  committed run records, 22 compared nothing and cannot move. The 269 merges recorded in 29 TS
  units were taken again with the pairing from the stored geometries: all 269 still merge. On the
  27 `run_data.json` the kept members make 0 new merges. What no record stores (the sampler's and
  the species dedup's dropped starts, and the recorded merges of the v0.9.0 and v0.10.0 t3 to t5
  records, which have no `run_data.json`) needs a re-run: 37 distinct plans, 6,898 s of recorded
  wall time, listed with their plans in the inventory. The four stored CREST blocks keep NHC 51,
  CPA 17, Ru 24 and 13.

### Documentation

- README: the status names v0.10.4; the Roadmap moves v0.10.4 to Built and adds the two items on the
  pre-optimisation conformer window under v0.11.0 and the v0.10.5 lines (the mirror and degeneracy check
  on the pairing, pairing hard cases II, the energy and rotational-constant pre-filter, an import ban
  and the dedup's runtime scaling).
- The three tutorials' ensemble tables carry the shipped, re-run and ensemble values, a sentence on what
  moved, the coverage, the window and the measured gap; Ru states F-4 plainly. The cases' `SOURCES.md`
  record the promoted ensemble runs.
- `docs/prd/v0.10.4/`: the design documents (`design/`), the register of discrepancies, the Phase 3
  body, the dedup bodies and the measurements.

### Known issues

- **RT-10 for NHC (open).** Both NHC pathways kept one member at the gate level: ten starts searched
  per pathway, all relaxed onto the seed's basin and merged, so K1e is the seed's own value. Whether
  that is a finding about NHC or about the search cap is open.
- **Search-cap coverage.** Every pathway reached `max_research` (10): the starts after the tenth in
  CREST's order were never searched (up to 135 of 136 for NHC TS5RR, 109 of 119 for CPA minor). The cap is
  a default of `TSEnsembleOptions` that a plan can set, not a constant.
- **`proline_N`** is carried as an open item and was not examined in v0.10.4 (TJ accepted it as listed).
- **Dedup wall time.** NHC 14.9 % and CPA 29.7 % of job wall time, above the 10 % line; a pre-filter
  before the pairing is a v0.10.5 question (no change in this version).
- **CPA's ensemble ee is interim** until v0.11.0: ADR-0101's pick follows the single negative mode on
  CPA only; NHC and Ru keep the old pick.
- **The Ru TS_cis kept-kept RMSD** of 2.80 Å (eta) against 2.32 Å (iRMSD) is unexplained; the verdict
  is the same.
- **The CPA openconf TS sampler** raises `ConformerInputError` (`ts_sampler._anchor`); it is backlog,
  not fixed, and no ensemble plan uses it.
- **Slice 03's identity re-run candidates were not promoted;** only the numbers under
  `docs/prd/v0.10.4/identity/` exist.

### Notes

- Ru's candidate bundle was re-exported with slice 12's code, not re-run.

## [0.10.3] - 2026-12-05

v0.10.3 runs the first metal catalyst-family case: the ethene [2+2] cycloaddition step of a chelated
Hoveyda-Grubbs-like ruthenium complex, from Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A*
**2022**, *126*, 720-732, DOI `10.1021/acs.jpca.1c09336`: the ethene π complex `int4atrans` to the
bottom-bound `TS_trans` or the side-bound `TS_cis`, each 100 atoms. The release record is
`docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`, written by `tests/e2e/acceptance_record_case.py` from the
E2E candidates. Eta's free energies, ΔG‡ and ΔΔG‡ quoted here are quasi-RRHO: Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI `10.1002/chem.201200497`; the literature values follow
the paper's own method. **The release waits on TJ's approval of ADR-0094.**

### One conformer per structure

v0.10.3's values come from one conformer per structure, the supporting information's geometry. In
TJ's words (2026-12-05):

> "For more accurate delta and delta delta G energies we likely need more conformations."

> "A missing conformer can make or break a energy berrier and/or selectivity"

Sampled conformer ensembles are planned for v0.10.4.

### Results (`engines.uma.rows`)

| Row | Quantity | Eta | Literature | Verdict |
|---|---|---|---|---|
| K1 | ΔΔG‡, TS_cis minus TS_trans (UMA) | +5.35 | 12.59 (derived) | sign gate, pass |
| K5 | ΔΔE‡, TS_cis minus TS_trans (UMA) | +2.42 | 10.78 (derived) | sign gate, pass |
| K2 | ΔG‡, `int4atrans` to TS_trans (UMA) | 15.92 | 18.94 (derived) | window [14.4, 20.0], pass |
| K3 | ΔG‡, `int4atrans` to TS_cis (UMA) | 21.26 | 31.53 (derived) | reported |
| K4 | ΔΔG‡, GFN2-xTB ALPB(toluene) single points plus UMA's quasi-RRHO correction | 4.80 | 12.59 (derived) | reported |
| K6 | ΔE‡, `int4atrans` to TS_trans (UMA) | 17.12 | 19.94 (derived) | reported |
| K1g | ΔΔG‡, TS_cis minus TS_trans (GFN2) | none | 12.59 (derived) | missing |

Values are in kcal/mol. K1 and K5 gate the sign only. Eta's gap between the two transition states is
much smaller than the paper's: +5.35 against 12.59 in ΔΔG‡ and +2.42 against 10.78 in ΔΔE‡. K2's
window states that eta reproduces its own earlier value, nothing about the paper's barrier.

### Expected against actual

- **GFN2 transition states (report-only).** Expected `missing`. Actual: both `missing`, TS_trans with
  `seed:ts_search_failed:max_steps` and TS_cis with `seed:ts_search_failed:mode_lost`, so K1g has no
  value.
- **GFN2 minimum (report-only).** As in the pre-build run, the GFN2 optimisation of `int4atrans`
  moves the N75-H79 proton to the ruthenium (N75-H79 1.055 to 2.318 Å, Ru0-H79 2.215 to 1.485 Å), a
  different species from the paper's.
- **TS_cis gains three ruthenium contacts.** The relaxed UMA TS_cis closes onto the ligand's N-aryl
  ring: against the supporting information's geometry, Ru0-N25 goes 2.821 to 2.607 Å, Ru0-C33 2.912
  to 2.177 Å and Ru0-C40 3.448 to 2.346 Å, and eta's perceived graph gains those three bonds. The
  planned stop rules did not cover it. K1, K3, K4 and K5 use this structure. The contacts are
  recorded, not gated.
- **Identity threshold.** Both transition states pass at the per-TS threshold of 0.35 (ADR-0094,
  PROPOSED), not at the default of 0.50:

  | UMA | Reaction overlap | Highest non-reaction overlap | Margin below the reaction overlap (at least 0.05) | Margin above the other (at least 0.03) |
  |---|---|---|---|---|
  | TS_trans | 0.420 | 0.283 | 0.070 | 0.067 |
  | TS_cis | 0.519 | 0.206 | 0.169 | 0.144 |

  Neither GFN2 search reached a frequency run, so GFN2 has no overlap to check.
- **σ is provisional.** σ = 1 on every node (`automorphism_cap`): each structure has more than 100000
  graph automorphisms with hydrogens. The true σ of these C1 structures is 1.

### Hydrogen check of the shipped UMA outputs

Each shipped UMA output was compared with its supporting-information input using eta's
`perceive_bonds`, offline, with no engine run. The input and the output each hold 50 bonds to
hydrogen.

| Shipped output | X-H bonds | New metal-to-heavy-atom contacts |
|---|---|---|
| `int4atrans`, UMA minimum | all kept, no H moved | none |
| TS_trans, UMA | all kept, no H moved | none |
| TS_cis, UMA | all kept, no H moved | Ru0-N25, Ru0-C33, Ru0-C40 |
| TS_trans, `gfn2_alpb_toluene` refine copy | all kept, no H moved | none |
| TS_cis, `gfn2_alpb_toluene` refine copy | all kept, no H moved | Ru0-N25, Ru0-C33, Ru0-C40 |

The GFN2 search rows are failed and are not shipped as results. New metal-to-heavy-atom contacts are
recorded, not gated.

### TJ's Phase 3 (2026-12-05)

TJ reviewed on pages and answered:

- Page record `verdicts/ru-v0103-phase3`, 20:46Z: UMA TS_trans confirmed; UMA TS_cis confirmed, with
  its three new ruthenium contacts shown; the K2 window [14.4, 20.0] approved, with the note "Might
  need more conformers."
- Page record `verdicts/ru-v0103-phase3b` version 17, 21:35Z: the GFN2 TS_trans, TS_cis and
  `int4atrans` rows confirmed as failed and report-only, each noted as an unwanted hydrogen transfer
  ("Yeah that's an unwanted hydrogen transfer"; "Another hydrogen transfer", twice).
- All 43 candidates of `16f80c4` are promoted to `tests/fixtures/v0.10.3/` (commit `2a52d3c`).
- The literature rows' transcription was confirmed earlier the same day (page record
  `verdicts/ru-v0103-transcription`, 15:11Z).

### Added
- **The ruthenium [2+2] case**: the three structures from the paper's supporting information, the
  graph, UMA and GFN2 plans, the measurements (`docs/prd/v0.10.3/measurements/PM.json`),
  `SOURCES.md` and a licence-inventory row (`test_ru_case.py`).
- **A tutorial**, `docs/tutorials/ru-metathesis-martinez2022.md` (`test_ru_tutorial.py`, and
  `tests/e2e/test_case_studies.py` runs it block by block).
- **Test-side**: `tests/e2e/derive_case_pm.py` gains an electronic-energy basis, an id alias and a
  sign basis for a structure with no converged second measurement.
- **Design export**: the v0.10.3 Draft PRD and Red Team report in `docs/prd/v0.10.3/design/`.
- The node electronic energy. `scheduler_run.json` holds `e_hartree_by_level` per graph node and
  level: the electronic energy of the member with the lowest free energy at that level, which for
  a multi-member node is not the object its ensemble G is. `eta-rxncat summary` writes it as a
  separate `node_energies` table and `node_energies.csv`, and a case may compare it with
  `energy: e` on a `node_difference` selector (ADR-0093). The change is additive: committed
  records, summaries and cases keep their bytes. Future re-runs of committed cases show the new
  table in candidate-versus-fixture deltas.
- A graph-described minimum in `case.yaml`: `identity: perceived_graph` with a `graph_key`, which
  `case check` recomputes from the structure's XYZ, for a minimum that has no SMILES.
- An SI energy printed in kcal/mol: `value_kcal_mol`, in place of `value_hartree` (exactly one of
  the two). The plausibility check reads hartree energies only.
- A per-transition-state identity overlap threshold, `min_forming_stretch_overlap` on a plan's TS
  template, read by both the full identity check and the core-only gate. A per-TS threshold applies
  at every level of its plan (ADR-0094, PROPOSED; the release waits on TJ's approval). The
  threshold and the highest non-reaction mode overlap are recorded with it.

  All three are additive: committed plans, cases and records keep their bytes.

### Changed
- The review export judges each TS at its own threshold.
- **Version 0.10.3** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.

### Documentation
- README: the ruthenium case study, the one-conformer label, and the Roadmap: v0.10.3 is built, and
  the planned point releases are renumbered, with v0.10.4 now structure identity and conformer
  ensembles.
- The case's `SOURCES.md` states the confirmed transcription, and the tutorial states the release's
  values and limits.

### Known issues
- The values rest on one conformer per structure (above).
- A metal bond rule is not part of this release (planned with charged-species support, v0.10.5); the
  case's topology audit is record-only.
- The signed reaction vector for breaking bonds (`breaking_bonds` in TS identity, ADR-0094) is not
  built; it comes with the first case that needs it.
- The header comment of the Ru `case.yaml` still says every row is unconfirmed, while the rows record
  `status: confirmed`. It is unchanged because the file's sha256 is pinned in the release record.

### Notes
- A recorded override on v0.10.2, which stands as shipped. TJ reviewed TS5RR's O69 to N85 proton
  transfer on a page (2026-12-05, 21:23Z) and kept the confirmation: "This is a acidic proton
  transfer. It's kind of being stabilized by both the nitrogen and the oxygen. I don't think this
  transfer changes anything."

## [0.10.2] - 2026-12-05

v0.10.2 runs the second catalyst-family case: the stereo-determining Michael addition of an
N-heterocyclic-carbene (NHC) homoenolate to an aminochalcone, from Wang, Y.; Qu, L.-B.; Wei, D.;
Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437-8446, DOI `10.1021/acs.joc.0c00769`. The experiment is
Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*,
6506-6510, DOI `10.1002/anie.201402620`. The release also changes the product code in one place: a
seeds-only transition-state ensemble no longer builds a relabelling table (below). The release
record is `docs/prd/v0.10.2/ACCEPTANCE_RESULT.json`, written by
`tests/e2e/acceptance_record_case.py` from the E2E candidates. Eta's free energies, ΔG‡ and ΔΔG‡
quoted here are quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
`10.1002/chem.201200497`; the literature values follow the paper's own method.

### TJ decisions
- **Q-E1 A**: the case is the four structures M4, R2, TS5RR and TS5SS. **Q-E3 A**: only ΔΔG‡
  (TS5SS minus TS5RR) on UMA may gate. **Q-E5**: "Gate on relaxed pair (Rec)": the gate is a sign
  gate on eta's relaxed pair.
- **E1** confirmed the transcribed printed values (2026-12-05).
- **Q-H1 B** (2026-12-05): the small product fix; the first run, which stopped both UMA transition
  states `dedup_capped` with no value, was run again under the same stop rules.

### Phase 3 (TJ's review, 2026-12-05)
TJ reviewed the transition states on a page (page doc `verdicts/nhc-v0102-phase3`, version 4) and
answered, verbatim:

> "NHC TS done"

- All three transition states are confirmed: UMA TS5RR, UMA TS5SS and GFN2 TS5RR (report-only).
- Promotion A: the 43 candidates of `fc4a936` are promoted to `tests/fixtures/v0.10.2/` (commit
  `048cffb`).

### Results (`engines.uma.rows` and `engines.gfn2.rows`)

| Row | Quantity | Eta | Literature | Verdict |
|---|---|---|---|---|
| K1 | ΔΔG‡, TS5SS minus TS5RR (UMA) | 3.48 | 5.34 (derived) | sign gate, pass |
| K3 | ΔG‡, M4 + R2 to TS5RR (UMA, 1 M) | 3.57 | 5.29 (derived, 1 M) | reported |
| K4 | ΔΔG‡, GFN2-xTB ALPB(toluene) single points plus UMA's quasi-RRHO correction | 2.87 | 5.34 (derived) | reported |
| K3g | ΔG‡, M4 + R2 to TS5RR (GFN2) | -1.90 | 5.29 (derived, 1 M) | reported |
| K1g | ΔΔG‡, TS5SS minus TS5RR (GFN2) | none | 5.34 (derived) | missing |

Values are in kcal/mol. K1 gates the sign only, on the UMA gas-phase ordering of the relaxed pair
(H86 on N85 in both). It says nothing about the paper's own sign, because the paper's pair is
protonated differently. No GFN2, ALPB, barrier or experimental value gates.

### Added
- **The NHC Michael-addition case**: the four structures from the paper's supporting information,
  the graph, UMA and GFN2 plans, the measurements (`docs/prd/v0.10.2/measurements/PM.json`),
  `SOURCES.md` and a licence-inventory row (`test_nhc_case.py`).
- **A tutorial**, `docs/tutorials/nhc-michael-wang2020.md`, with a bimolecular reactant reference
  (`test_nhc_tutorial.py`, and `tests/e2e/test_case_studies.py` runs it block by block).
- **Test-side tools**: `tests/e2e/derive_case_pm.py` reads any case's measurement records
  (`test_derive_case_pm.py`), and `tests/e2e/case_ts_review.py` lists each transition state's
  imaginary mode and start-to-end bond changes.
- **Design export**: the v0.10.2 Draft PRD and Red Team report in `docs/prd/v0.10.2/design/`.

### Fixed
- A seeds-only transition-state ensemble no longer fails `dedup_capped` on a graph with more
  automorphisms than `max_automorphisms`, because nothing is compared with the seed.

### Changed
- Scope change: v0.10.2 was planned with no `src/` change except the version. This fix of about
  10 lines is the one exception (TJ, 2026-12-05). The broader fix, heavy-atom-only permutations
  for large non-metal graphs, is planned for v0.11.0.
- **Version 0.10.2** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.

### Documentation
- README: the NHC case study, the Roadmap's v0.10.2 line and its new order of the planned point
  releases (Ru, charged-species support, Ir, Pd, a second NHC case, Ni, Rh), the Falcone & Grayson
  citation on the v0.10.1 line, and one line for the sister project Eta-TSOpt.
- The case's `SOURCES.md` states the confirmed transcription, and the tutorial's GFN2 section and
  K4 row state what the release's record holds.

### Known issues
- **GFN2, expected against actual (report-only, never gated).** Expected: the GFN2 transition-state
  rows `missing`. Actual, in the release's rerun: TS5RR **converged** (one imaginary mode,
  −109.03 cm⁻¹), with H86 on O69, the paper's protonation, unlike UMA's relaxed pair; TS5SS is
  `missing` (`seed:ts_search_failed:max_steps`); K1g is `missing`; K3g is reported at
  −1.90 kcal/mol (quasi-RRHO, Grimme 2012).
- **σ is provisional on the transition states.** Each has more than 100000 graph automorphisms, so
  σ = 1 is recorded and G is provisional.
- **TS5RR's proton moves.** From the printed geometry to the UMA transition state, H86 leaves O69
  for N85 (O69-H86 1.089 to 1.693 Å, N85-H86 1.382 to 1.039 Å). TS5SS keeps H86 on N85. Eta's pair
  therefore differs in protonation from the paper's.
- **A product gap, planned for v0.11.0: record, never exclude, a bond change within the TS's
  declared active set (case: nhc-michael-wang2020 TS5RR, H86 O69→N85); the NHC E2E is its
  regression.**
- **The broader automorphism fix is planned for v0.11.0**: heavy-atom-only permutations for large
  non-metal graphs, which a sampled ensemble of a 100+-atom transition state would still need.

## [0.10.1] - 2026-12-04

v0.10.1 adds a case-study harness and a literature-value policy, and runs the first catalyst-family
case, the chiral phosphoric acid-catalysed 2-aza-Cope rearrangement of Falcone, B. N.; Grayson,
M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI `10.1039/d0ob02458a`. The release record
is `docs/prd/v0.10.1/ACCEPTANCE_RESULT.json`, written by `tests/e2e/acceptance_record_case.py` from
the E2E candidates. Eta's free energies, ΔG‡ and ΔΔG‡ quoted here are quasi-RRHO: Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI `10.1002/chem.201200497`; the literature values
follow the paper's own method (its M06-2X thermal corrections).

### TJ decisions
- **Q-V1 A**: the case's two transition states take a per-node forming window of [1.55, 2.55] Å for
  C5-C10. The default C-C window is [1.90, 2.90] Å; the printed structures are at 1.813 and 1.770 Å.
- **Q-S1** confirms the paper's printed 21.9 kcal/mol as a known mismatch. **E1** confirmed every
  printed value and **E2** the four structures with their index lists (2026-12-03).
- The windows K1 [21.9, 28.4] and K2 [-10.7, -5.2] kcal/mol are accepted at Phase 3.

### Phase 3 (TJ's review, 2026-12-03)
TJ reviewed the bundle on a rendered page and answered, verbatim:

> "The geometries look good. The TS looks good. Seems like the energy difference may be due to a
> conformational change in A-1 or the method used. Approve these."

- The answer is A: the 29 candidates of `8ad7883` are promoted to `tests/fixtures/v0.10.1/`
  (commit `5092806`, byte-equal to the candidates), and the K1 and K2 windows are accepted.

### Results (UMA, `engines.uma.rows`)

| Row | Quantity | Eta | Literature | Window / verdict |
|---|---|---|---|---|
| K1 | ΔG‡, A-1 to TS-1-major | 27.27 | 22.011 (derived) | [21.9, 28.4], pass |
| K2 | ΔG, A-1 to B-1 | -6.38 | -11.029 (derived) | [-10.7, -5.2], pass |
| K3 | ΔΔG‡, minor minus major | 2.08 | 1.26 | reported |
| K6 | ΔΔG‡ with GFN2 ALPB(toluene) single points | 4.25 | 1.21 | reported |

Values are in kcal/mol. A window is eta's UMA reproducibility at the paper's structures, not
agreement with the paper: the paper's -11.029 lies outside K2's window. K2 is gated, not
report-only, because optimising B-1 on UMA and on GFN2 neither breaks N7-H13 nor forms O31-H13
(release specification, T9). On GFN2 both minima computed (ΔG of A-1 to B-1 -2.95, reported) and
neither transition state did (below). No GFN2 value or experimental value gates.

### Added
- **Case-study harness** (`eta_rxncat.casestudy`): a strict `case.yaml` (schema 1) of structures,
  literature values, derivations and comparisons; `eta-rxncat case check` and `case compare`
  (`tests/unit/casestudy/`, `test_case_cli.py`).
- **Literature-value policy** (`docs/case-studies/POLICY.md`): two independent transcriptions, a
  page locator and quote, confirmation before a row gates, windows from a committed measurement
  basis (ADR-0089, proposed).
- **Seeds-only runs** (`seeds_only_bool`, conformer and TS ensemble options) and a
  **per-transition-state forming window** (`forming_window_angstrom`). Both are off by default and
  change no existing plan digest or stage key (`test_seeds_only_window.py`,
  `test_export_forming_window.py`). A seeds-only search calls no sampler (openconf, ETKDG or
  CREST), and its records and review pages say `sampler_used: seeds_only`
  (`test_seeds_only_sampler_record.py`).
- **The CPA 2-aza-Cope case**: four 123-atom structures from the paper's supporting information,
  UMA and GFN2 plans, measurements and `SOURCES.md` (`test_cpa_case.py`).
- **Case page** in the review bundle, from an optional RunData `case` section
  (`test_case_section.py`), and a **tutorial**, `docs/tutorials/cpa-aza-cope.md`, that
  `tests/e2e/test_case_studies.py` runs block by block (`test_tutorial_runner.py`).
- **Acceptance record** generator for a case (`test_acceptance_record_case.py`).
- **Design export**: the v0.10.1 Draft PRD and Red Team report in `docs/prd/v0.10.1/design/`.

### Changed
- **Version 0.10.1** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`.
- `tests/unit/test_identity.py` places the 0.10.x point releases at v0.10.0's Roadmap position.
- Rebased onto v0.10.0: v0.10.1's two lore proposals are filed as ADR-0089 and ADR-0090.

### Documentation
- README: the Case studies section, the Roadmap's v0.10.1 line, and the Falcone & Grayson
  reference; `SOURCES.md`, the tutorial, the policy and the licence inventory corrected after the
  slice audits.

### Known issues
- **GFN2 finds neither transition state.** Both end `seed:ts_search_failed:no_reaction_mode`: at
  the first P-RFO step no initial-Hessian mode overlaps the forming stretch by 0.60
  (`optimize/prfo.py:513`). It is deterministic and report-only; it is not
  `wall_time_exceeded`, which the pre-build runs gave.
- **No transition-state topology records exist** under the seeds-only plan: the audit compares
  searched samples with the seed, and a seeds-only node has none. The "four structures" of topology
  records in the release specification over-asked; the identity validation applies to the
  transition states instead.
- **The third figure of the reported-only rows varies between GPU runs.** A rerun gave K3 2.09
  and ee 94.3 % against 2.08 and 94.2 %.
- **The v0.10.1 candidate case page repeats "and the cited printed values"** in its licence line.
  The tutorial source is fixed; the next run's page reads it once. The reviewed bundle is not
  rebuilt.
- **TJ's observation, not a finding: the offset from the paper's ΔG.** Eta's offset of about 5
  kcal/mol from the paper's ΔG may come from a conformational change in A-1, or from the method.
  The paper's A-1 against eta's UMA-optimised A-1 (SI atom order, from 0) gives C5-C10 3.356 against
  3.645 Å, N7-H13 1.676 against 1.605 Å and H13-O31 1.020 against 1.024 Å; the transition-state and
  B-1 geometries stay close to the paper's. A relaxed A-1 that ends up lower would raise both K1 and
  K2, which fits the offset. A later release may test this (for example, UMA single points at the
  paper's A-1 against eta's A-1), on TJ's call. Nothing is added to v0.10.1.

## [0.10.0] - 2026-12-04

v0.10.0 makes openconf the default conformer search for minima and transition-state (TS)
ensembles, adds frozen atoms, metal-complex species and a copper TS, and adds CREST as an opt-in TS
sampler. The release record is `docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`, written by
`tests/e2e/acceptance_record_v0100.py`. Every free energy, ΔG‡ and ΔΔG‡ quoted here is quasi-RRHO:
Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI `10.1002/chem.201200497`. Where a claim
names a test or a record key, that is its evidence. The tutorial is
`docs/tutorials/openconf-conformers.md`.

### Breaking

- **Python 3.12 or 3.13 is required; 3.11 is no longer supported.** The new core dependency
  openconf 0.0.21 needs Python 3.12 or newer (`test_package.py`).
- **The default conformer search is openconf, not ETKDG**, for minima and for TS ensembles.
  `sampler: etkdg` runs v0.9.0's search with v0.9.0's stage options (`test_minima_sampler.py`,
  `test_ts_openconf.py`). Committed plans keep their `plan_sha256` (`test_dump_stability.py`).
- **Results differ from v0.9.0, including TS ensembles.** TJ accepted that TS ensembles would
  shrink to openconf's samples (1–5 members per template) and that selectivities would move
  (Q-T2 B). What Tiers 1–5 measured (`tier_delta`, `tiers`): the Tier 1 diene keeps 5 conformers on
  GFN2 and goes from 6 to 5 on UMA; every Tier 3 and 4 TS ensemble holds one member on both
  versions, with a different origin in several (v0.9.0 `perturb`, now `seed` or `openconf`); the
  Tier 4 ΔΔG‡ values change by less than 0.001 kcal/mol; the Tier 5 UMA dimethylamine gap is
  −6.85 kcal/mol on both.

### Added

- **openconf adapter** (`eta_rxncat.conformers.openconf_sampler`), pinned to 0.0.21: deterministic,
  restores the global random state, refuses another version, builds metal complexes ligand by ligand
  with dative donor bonds (`test_openconf_sampler.py`). openconf's force-field energies only select
  conformers; they are never reported or used in a result.
- **`sampler_used` in every record, the review bundle and `samplers.csv`**; for organic molecules a
  closed list of openconf failures falls back to ETKDG, recorded `etkdg_fallback`; a metal input
  fails with `openconf_failed:<code>` instead (`test_minima_sampler.py`, `test_sampler_records.py`).
- **`openconf_torsion_supplement: diene_v1`** (default), `none` for openconf's own library
  (TJ Q-T1b A; `test_openconf_sampler.py`).
- **Frozen atoms**: forming-bond atoms, the constrained core, the face closure and the new
  `selectivity_atoms`, recorded with their reasons; held in sampling and in pre- and graft
  relaxation, never in P-RFO (TJ Q-O5; `test_frozen_atoms.py`).
- **`dedup_capped`**: reaching the automorphism cap is a recorded per-node outcome, and the plan
  goes on; metal-containing inputs dedup on heavy atoms (`test_frozen_atoms.py`).
- **`identity: perceived_graph`** species for molecules without a usable SMILES, such as metal
  complexes; a symmetry number at its cap is recorded `provisional` and propagates to the ΔG rows
  that use it (`test_graph_species.py`, `test_sigma_provisional.py`, `test_sigma_propagation.py`).
- **A copper hydrocupration TS and its minimum** (`tests/e2e/data/openconf_cu/`), derived from
  openconf's Rowan example; no paper. Located on GFN2 and UMA; the UMA minimum recipe passed
  (`cu_ts`, `cu_min`; `test_cu_plans.py`, `test_cu_minimum.py`). TJ judged the four structures on
  its review page good.
- **TS review rows** (`ts_review`): per gated TS, the imaginary mode and the distance changes along
  it, with an empty verdict column; and the per-tier delta against v0.9.0 (`test_ts_review.py`,
  `test_five_tier_harness.py`).
- **CREST 3.0.2 as an opt-in TS sampler** (`sampler: crest`, `crest_method: gfnff|gfn2`), with a
  user-provided binary, a per-run cache of CREST's raw output, a post-placement bond and clash
  check, no fallback on failure, and a `crest_vs_openconf` comparison step. Not Breaking: the
  default is unchanged (TJ CREST Q1 A; `test_crest_options.py`, `test_crest_sampler.py`,
  `test_crest_wiring.py`, `test_crest_cache.py`, `test_crest_ensemble.py`; `crest_t5_uma`,
  `crest_cu_ts_uma`, `crest_loose_pucker_diagnostic`). CREST: Pracht, P. et al. *J. Chem. Phys.*
  **2024**, *160*, 114110, DOI `10.1063/5.0197592`; Pracht, P.; Bohle, F.; Grimme, S. *Phys. Chem.
  Chem. Phys.* **2020**, *22*, 7169–7192, DOI `10.1039/C9CP06869D`.

### Changed

- **Hydrogen relabels are the same chemistry.** A TS sample or audited structure that differs only
  in which equivalent hydrogen sits where (same heavy-atom bonds, same H count per heavy atom) is
  accepted, relabelled before the face, orientation and dedup checks, and the rule that accepted it
  is recorded (TJ Q-C10 B; `test_h_relabel.py`, `test_h_relabel_export.py`).
- **Forming H–C bonds have their own distance window, 1.2–1.9 Å** (TJ Q-HC1 A;
  `test_ts_pair_windows.py`, `test_ts_windows.py`). TJ's 7 good TSs with a forming H–C bond lie
  inside it.
- **The Tier 3 and 4 TS topology row** checks every existing sample audit (at least one) and reports
  a seed-only TS node by name instead of failing it (TJ; `test_five_tier_harness.py`; row
  `ts_topology_seed_only_nodes`).

### Notes

- **s-cis.** openconf's default returned no s-cis conformer of the Tier 1 diene. The cause was one
  torsion rule, `crystalff_205`, which allows that rotor only 180°, not energy: s-cis sits
  1.31 kcal/mol above s-trans under MMFF. The default `diene_v1` supplement restores it
  (TJ Q-T1b A). Reported row `t1_scis_supplement`: 8 of 10 openconf conformers s-cis with the
  supplement, 0 of 2 without; 3 of 5 engine-optimised members s-cis on both engines.
- **proline_N** is recorded `not_handled` (`proline_n_openconf`): no distinct openconf member on
  UMA or GFN2.
- **Pinned-bounds ETKDG is dropped**, from v0.10.0 and from the v0.10.2 slot (TJ CREST Q6 A). It
  was v0.9.0's planned fix for the proline-enamine embedding; under openconf `TS_proline_N` gets a
  sample, and `sampler: etkdg` still embeds none.
- **Summary output**: `eta-rxncat summary` writes one more file, `samplers.csv`; graft
  pre-relaxation and its cache key now hold the core plus the face closure.

### TJ decisions

- **Q-O1 A** openconf a core dependency, Python 3.12+; **Q-O2 B** openconf the default;
  **Q-O3 B**; **Q-O4 B** the openconf Cu TS; **Q-O5 A** frozen atoms = active plus selectivity and
  outcome atoms; **Q-O6 C** proline_N decides pinned-bounds; **Q-N2 B** openconf-only minima;
  **Q-R1 B** relax the Cu TS downhill on UMA; **Q-R2** organic ETKDG fallback, metals fail clearly;
  **Q-T1b A** the diene supplement; **Q-T2 B** TS ensembles from openconf samples only;
  **Q-P4 A** the Cu forming bonds; **Q-C10 B** fix H relabels now; **Q-HC1 A** the H–C window.
- **CREST Q1 A** opt-in, openconf stays the default; **Q2 A** keep the frozen-atom definition and
  report one loose-pucker test; **Q3 A**, **Q4 A**, **Q5 A**, **Q6 A** (reruns, GFN-FF default,
  the v3.0.2 binary, pinned-bounds dropped).

### Phase 3 (TJ's review)

TJ reviewed the Phase 3 page and answered, verbatim:

> Done reviewing eta. All verdicts in
> 1. Promote
> 2. It's real
> 3. Write the docs and close v0.10.0

All 26 transition states on the page are marked good, with no notes (3 copper ones carried over from
his earlier copper page, where he also confirmed the copper minimum). The CREST copper member is
confirmed as a real, distinct TS conformer. Every candidate set is promoted to
`tests/fixtures/v0.10.0/` (commit `703b2dd`).

### Known issues

- **s-cis can still be missed** for conjugated rotors `diene_v1` does not cover: dienes without a
  terminal `=CH2`, enones and other heteroatom conjugation (enol ether C–O, enamine C–N, acid C–OH,
  nitrosoarene C–N) and aryl–vinyl bonds.
- **proline_N gets no second transition state** from openconf (`proline_n_openconf`), and CREST's
  five searched starts also merged into the one saddle (`crest_t5_uma`).
- **`TS_proline_O` locates no transition state** on either engine (`no_reaction_mode`), as in
  v0.9.0, so the proline O/N gap is not computable (`tiers.t5.uma`, `tiers.t5.gfn2`). On GFN2 no
  Tier 5 TS seed converges.
- **`TS1a_n` is seed-only on GFN2**: openconf gives nothing beyond the seed pose, so no sample is
  searched (`t3.ts_topology_seed_only_nodes`, `t4.ts_topology_seed_only_nodes`).
- **Metal TS searches need openconf's `transition_metal` preset.** The TS default preset, `rapid`,
  gives no sample on the copper TS.
- **UMA memory.** The Tier 5 CREST run on UMA peaked at 6770 MiB resident, above its 6400 MB host
  reservation.
- **A loose pucker was not located as a transition state**: the one search from CREST's other-pucker
  start relaxed back to the seed (`crest_loose_pucker_diagnostic`).

## [0.9.0] - 2026-12-02

v0.9.0 audits the covalent bonds of every optimised structure, writes sortable summary reports, adds
topology and conformer views, and runs Tiers 1–5 through one harness. The release record is
`docs/prd/v0.9.0/ACCEPTANCE_RESULT.json`, written by `tests/e2e/acceptance_record_v090.py` from the
E2E candidates and the verdict runs; the counts, exit codes and skips of those runs are its
`verdict` key. Every free energy, ΔG‡ and ΔΔG‡ quoted here is quasi-RRHO: Grimme, S. *Chem. Eur.
J.* **2012**, *18*, 9955–9964, DOI `10.1002/chem.201200497`. Where a claim names a test or a record
key, that is its evidence.

**Changed default: minima are gated on topology.** A conformer whose covalent bonds differ from its
declared SMILES graph is now dropped before deduplication and the energy window
(`topology_policy: gate`, the default; `report` keeps it and records the change;
`test_species_topology.py`). In this release's E2E it excluded no species member: all 523 species
audits were kept and intact. The exclusions the E2E did make are transition-state samples the
ensemble gates dropped, 16 over the ten runs
(`missions/release-0.9.0/slices/06-five-tier-e2e-phase3/proof/excluded-samples.json.txt` and
`PHASE3-BODY.md` item 7).

### TJ decisions
- **Q-C1 B** eta computes the cycle's closing minima; **Q-C2 B** the nitrosobenzene-dimer pathway
  is out of scope; **Q-C3 A** the dimethylamine pair runs unmapped; **Q-C4 A** minima are gated per
  conformer member; **Q-C5 B** topology, conformer and frequency views; **Q-C6 A** candidates are
  ranked by a declared objective; **Q-C7 A** GFN2 and UMA run all five tiers.
- **Q-R1 A** if UMA misses a window margin the row checks the direction only; **Q-R2 C** the
  frequency view is a mode table only.
- **Part C (v0.8.0 review), "A: Keep it"**: the stalled-conformer retry is kept (documented below).
- **Tier 5 transcription, Decision 1 "C: Run both", Decision 2 "A: All correct"**: N-14 runs as a
  fifth transition-state node, report-only.
- **Tier 5 PM1, Decision 2 "A: Default per element pair"**; **Decision 1 "A: Report-only"**: the
  proline O/N pair is reported, never gated.

### Phase 3 (TJ's review, 2026-12-02)
TJ reviewed the bundle and answered **all of Part A "A"** (A1–A5, A5b and A7 all A; items 6, 8 and
9 were information only), which clears the release gate.
- **A1** the visual audit holds, with his notes recorded as observations; **A2** the forming-bond
  window for C–N and C–O is confirmed at [1.55, 2.55] Å; **A3** the eight Tier 1–4 runs are
  promoted; **A4** the gated UMA dimethylamine result is accepted: the gap ΔG(N-14′) − ΔG(O-13) is
  −6.85 kcal/mol against the literature −3.7 (Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.*
  **2004**, *126*, 13912–13913, DOI `10.1021/ja0464746`; `tiers.t5.uma`); **A5** the proline pair
  is accepted as report-only; **A5b** the latent embedding issue ships and is fixed in the next
  release; **A7** the exclusions are accepted as they stand.
- The promotion is commit `7ac5598`: `tests/fixtures/v0.9.0/`, the eight Tier 1–4 runs, 118 files,
  byte-equal to the candidates. Tier 5 stays a candidate (accepted as reported or report-only).

### Added
- **Covalent topology audit** (slice 01): `eta_rxncat.orchestrator.topology_audit` compares each
  species member, transition-state sample and refined transition state with the declared graph using
  `perceive_bonds` (RDKit `DetermineConnectivity` defaults: covalent-radius sum + 0.45 Å, one bond
  per hydrogen). Plan fields `topology_policy` and `spectator_rings` are digest-neutral, so every
  committed v0.8.0 plan keeps its `plan_sha256` and `export` accepts a v0.8.0 run and plan
  (`test_topology_audit.py`, `test_plan_compat_v090.py`, `test_plan_digest_pins.py`).
  `SchedulerRun.topology_audits` records them. The TS gates, exclusions and results are unchanged
  (`test_ts_topology_record.py`, `test_refine_topology.py`, `test_scheduler_topology.py`).
- **Tier 5 data and cycle** (slice 02): the nine structures of Cheong and Houk, transcribed twice
  and pinned by sha256, with a checker, `tests/e2e/data/e2e9/SOURCES.md`, run plans and a minimal
  one-pair cycle (`test_e2e9_tier5_data.py`).
- **Summary reports** (slice 03): `eta_rxncat.orchestrator.reporting` and `eta-rxncat summary`
  write byte-deterministic `summary.json` and CSVs, pair runs with plans by digest and rank
  candidates by ΔΔG‡ (kcal/mol), largest first, then `candidate_id` (`test_reporting.py`,
  `test_summary_cli.py`).
- **Bundle views** (slice 04): optional RunData `topology` and `conformers` sections and the
  topology, conformer and frequency mode tables, under the unchanged Content-Security-Policy
  (`test_views_v090.py`).
- **Five-tier harness** (slice 05): `tests/e2e/five_tier.py`, one named row per assertion, each
  shown to fail on a mutated record (`test_five_tier_harness.py`).
- **Forming-distance window per element pair** (slice 08): C–N and C–O use [1.55, 2.55] Å, C–C is
  unchanged (`test_ts_pair_windows.py`, `test_ts_windows.py`, `test_pair_window_invariance.py`).
- **Five-tier E2E and record** (slice 06): ten tier × engine runs, 82 rows, 45 pass, 0 fail, 21
  reported and 16 not computable, no stall, with the review bundle of 22 sub-bundles (177 files,
  63.6 MB) and `docs/prd/v0.9.0/E2E_FIVE_TIER.md` (`totals`, `stalls`, `bundle`). The M12 browser
  smoke passed 1037 checks in Chrome and in Firefox.
- **Design export** (slice 07): the v0.9.0 Draft PRD and Red Team report in
  `docs/prd/v0.9.0/design/`.

### Changed
- **Version 0.9.0** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`
  (`test_identity.py`, `test_package.py`).
- **Topology gate default** (above).
- **Tier 4 in the harness** relaxes the exo graft on the run's engine before the pruned run, as
  v0.8.0's E2E did (slice 10, harness only).
- **Float-output pins** are snapshots compared at `rel_tol=1e-12`, so the suite passes in both
  `uv.lock` numpy forks (slice 11, tests only).
- **A row scoped to one engine** that the other engine cannot compute is `not_computable`, not
  `fail` (slice 06).

### Fixed
- **A transition state or species that cannot embed no longer ends the run** (slice 09): it is
  recorded as `seed:no_embedding` or `no_embedding` and falls through to the next template
  (`test_no_embedding_ensemble.py`, `test_no_embedding_plan.py`, `test_no_embedding_refine.py`).
- **A forming bond to a terminal atom has a face** (slice 12; a limitation since v0.7.0), and a
  forming bond the perceiver sees is no longer counted as a bond by the sampler or the face
  descriptor (`test_terminal_face_ensemble.py`).

### Documentation
- **The stalled-conformer retry**: after a `reoptimize` level, a conformer whose re-optimisation
  stalled is retried by a later `single_point` level, because stalls are not cached (eta's existing
  retry rule, kept by TJ; README, v0.8.0 Features; `test_cure_adoption.py`). No code change.
- README: the v0.9.0 Features section, Roadmap and `eta-rxncat summary`; the v0.1.0–v0.7.1 design
  records were re-exported with the fixed placeholder exporter.

### Known issues
- **Latent: the proline-enamine fragment does not embed with the 5-atom anchor map.** It embeds 10
  of 10 with no map or at most 3 anchors and 0 of 10 with 5; the E2E run itself computed that node.
  The next release fixes it with pinned-bounds ETKDG, then CREST (TJ).
- **The connectivity check may be too strict (TJ's observation, Phase 3 A7).** Of the samples
  excluded `connectivity_changed`, TJ judged `TS_dma_O` O_13 samples 6 and 10 to be good transition
  states; sample 8 is bad, which agrees with the exclusion; N_14 sample 0 is good. He also sees
  conformer search producing unrealistic geometries that change bonding on optimisation. Both are
  carried to the conformer-search work; the exclusions stand.
- **Tier 5's proline O/N selectivity is report-only.** UMA gets the sign wrong at the SI geometries,
  and neither UMA nor GFN2 finds an O-attack saddle from the SI O-Anti-10 structure (UMA reports
  `no_reaction_mode`; `tiers.t5.uma`, `tiers.t5.gfn2`), so no proline gap, span or cycle value was
  computed. At B3LYP/6-31G(d) that structure is a stationary point whose imaginary mode is not the
  C–O formation (overlap 0.33; mission `SPEC.md` T16). GFN2 does not converge the dimethylamine
  transition states either; its gated rows are reported (ADR-0047).
- **The C–N and C–O forming window** is a core default per element pair, [1.55, 2.55] Å, not a
  per-template value; X–H windows are left to v0.10.5.
- **The selectivity runner's downstream species call** (`run_species` in
  `orchestrator/selectivity.py`) catches no failure: an empty ensemble or an embedding failure
  there still ends the run, unlike scheduler nodes. This predates v0.9.0, and Tier 4 passes.
- **The T1 constrained geometric case** reaches one of two different minima, at 0.0160 or 0.0224 Eh
  (about 4 kcal/mol apart), depending on numpy's last bits (2.4.6 or 2.5.5); both converge with
  |φ| ≤ 0.01°. Slice 11 did not pin it per fork: its test accepts either fork's documented
  recovery-ladder prefix, starting at `tric`
  (`test_optimize_geometric.py::test_planar_t1_dihedral_constraint`). It is not fixed in v0.9.0
  (mission `SPEC.md` T19).
- **Carried, deferred** (mission §3): the integration policy scanner residuals (R44); multi-site
  forming bonds; the `mace` environment guard (R14); `PotentialResult` floats; the review page's red
  frequency-failure box; CSP tightening; the finite-difference Hessian's missing grid response;
  promoting private helpers to public; `PLAN_VERSIONS` lacks v0.10.x.

### Process and plans (no change in this release)
- From v0.10.1 the build and E2E UMA memory floor is 8 GiB (`--ram-mb 6144`), TJ's Part C.
- Planned: a ledger chore slice, and the viewer's default trajectory on the v0.10.x polish list.

## [0.8.0] - 2026-12-01

v0.8.0 runs a whole `ReactionGraph` as a graph: one run plan, a scheduler with crash recovery, the
energetic span model, geomeTRIC in its own process and a network view on the review page. The
release record is `docs/prd/v0.8.0/ACCEPTANCE_RESULT.json`, written by
`tests/e2e/acceptance_record_v080.py` from the promoted E2E candidates and the verdict runs; the
counts, exit codes and skips of those runs are its `verdict` key. Every free energy, ΔG‡ and ΔΔG‡
quoted here is quasi-RRHO: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
`10.1002/chem.201200497`. Where a claim names a test or a record key, that is its evidence.

### TJ decisions
- **Q-B1 A**: geomeTRIC runs in a child process, the engine stays in the parent over a pipe, and an
  inactivity watchdog replaces the in-process wall budget.
- **Q-B2 A**: the energetic span analyzer is validated on worked examples transcribed from the
  cited papers (TJ supplied the PDFs, Q-PM6 A) and wired to the scheduler with a fake engine.
- **Q-B3 C**: a full DFT transition-state refinement (P-RFO on DFT Hessians) of TS1a_n is the
  acceptance. It was measured first and fits (resolve PM4: 4 P-RFO steps in 218 s).
- **Q-B4 B**: Cytoscape.js is vendored, pinned and integrity-checked, with a static table that
  needs no JavaScript beside it.
- **Q-PM1 A**: the geomeTRIC child runs with 4 BLAS threads. **Q-PM4H A**: the Cartesian-d GPU
  Hessian is analytic within a 2e-4 limit. **Q-PM6 A**: the energetic span PDFs are transcribed.
  **Q-PM4H follow-up**: "Measure a 2nd functional" (B3LYP, see Changed).
- **Refinement chain A**: "latest changed geometry"; **citations**: every paper eta uses is in the
  README References, by DOI, arXiv id or URL with version or date, and a test fails on an uncited
  DOI (`tests/unit/test_references.py`).

### Phase 3 (TJ's review, 2026-12-01)
TJ answered the review batch (advisor relay `<queue-item>`): **Part A, "All A (Recommended)"**.
- A1 the visual audit of the review bundle holds; A2 the four Tier 4 runs are promoted; A3 the one
  excluded sample in the GFN2 unmapped-endo run is accepted as reported (`pre_relax_failed:
  CoreDisplacementError` where v0.6.0 had `ts_search_failed:no_reaction_mode`; members and energies
  are equal and the audit's rerun reproduces it); A4 only `kill_resume_mid_job.xtb` is promoted;
  A5 all 13 HF-13 runs are promoted; A6 `dft_ts1a_n` is promoted; A7 every energetic-span
  transcription is confirmed, at both temperatures (323 K, JCC Table 3, and 298.15 K, ACR Fig. 1);
  A8 the review bundle size is accepted (20 sub-bundles, 161 files, 40.1 MB; `bundle`).
- **Part C, "A: Keep it (Recommended)"**: the stalled-conformer retry is kept and is documented in
  v0.9.0. v0.8.0 does not change it.
- The promotion is commit `dc3e40e`: `tests/fixtures/v0.8.0/`, 19 run directories, 84 files,
  byte-equal to the candidates. Not promoted: the 18 harness `proof.json` host records (the publish
  gate refuses home paths in a new fixture), `kill_resume.xtb`, `exo_start.*` and `review/`.

### Added
- **Run plan and binder** (slices 02, 07): `RunPlan`, `CycleSpec`, `SchedulerRun` and their parts in
  `eta_rxncat.core.run_plan_models` (`extra="forbid"`, graph schema 1 unchanged);
  `bind_plan` validates every binding before any engine call and `plan_from_candidate` turns a
  v0.7.0 enumerator candidate into a plan. For both Tier 4 inputs the bound specs equal the
  v0.6.0 harness's field by field and the stage keys are byte-equal
  (`tests/unit/orchestrator/test_run_plan.py`, `test_run_plan_candidate.py`).
- **Scheduler** (slices 08, 09, 21): `eta_rxncat.orchestrator.scheduler` runs a plan tier by tier in
  priority order, evaluates the typed pathway gates between tiers, falls through ranked template
  and species fallbacks, builds engines lazily and releases them between level groups, and holds a
  single-writer lock beside the store (`StoreInUseError`, v0.7.1 known issue R35 closed:
  priority-2 TS nodes now run). Refinement levels `single_point`, `reoptimize` and `ts_refine`, and
  a refine chain that starts each level from the latest changed geometry
  (`test_scheduler.py`, `test_scheduler_runlock.py`, `test_refine_scheduler.py`,
  `test_refine_kinds.py`, `test_refine_chain.py`).
- **Crash recovery and incremental stages** (slice 10): rerunning a plan on its store resumes it;
  an added level computes only its own tasks; SIGKILL at each engine call of the toy plan, then
  resume, gives a byte-equal result projection (`test_resume.py`, `test_resume_toy.py`,
  `test_incremental_stage.py`; E2E `g10`, `g9.all_hit_rerun`).
- **Energetic span** (slice 03): `eta_rxncat.orchestrator.energetic_span` computes the energetic
  span, TDI and TDTS (with the TDTS-before-TDI flag), the sum-over-states turnover frequency and the
  degrees of TOF control, and refuses an unbalanced cycle. It reproduces worked examples from
  Kozuch and Shaik (*Acc. Chem. Res.* **2011**, *44*, 101–110, DOI `10.1021/ar1000956`), Uhe,
  Kozuch and Shaik (*J. Comput. Chem.* **2011**, *32*, 978–985, DOI `10.1002/jcc.21669`) and Singh
  and Sunoj (*J. Phys. Chem. A* **2019**, *123*, 6701–6710, DOI `10.1021/acs.jpca.9b04284`) within
  the printed precision (`test_energetic_span.py`, `test_energetic_span_examples.py`); a toy cycle
  runs from graph to scheduler to analyzer to run data against a hand-computed oracle
  (`test_scheduler_wiring.py`). No cycle is computed with real engines in this release.
- **Out-of-process geomeTRIC** (slices 05, 06, 20): `GeometricOptimizer` runs geomeTRIC in a
  watched child process that imports only geomeTRIC and NumPy; a Python stall, a blocking native
  call and a CPU-spinning native call are each killed and recorded; stale worker directories are
  swept (`tests/unit/optimize/test_geometric_worker.py`, `test_worker_stale_dirs.py`,
  `test_scratch_cwd.py`; E2E `g11`).
- **Run data and CLI** (slices 11, 19, 12): RunData v1 gains optional `network`, `cycles` and
  `run_summary` sections (the shipped v0.7.0 reader loads a v0.8.0 document,
  `tests/unit/review/test_lenient_v070.py`), exported from a `SchedulerRun` with its
  `TSUnitRecord`, `SpeciesUnitRecord` and `StallRecord` rows (`test_scheduler_export.py`).
  `eta-rxncat run PLAN --store STORE [--out DIR]` runs a plan into a store and writes
  `scheduler_run.json` and, with `--out`, `run_data.json`; failures are one `error: <code>` line.
- **Network view** (slice 12): vendored Cytoscape.js 3.35.0 (MIT) draws the reaction network in the
  review bundle, beside a static network and cycle table that needs no JavaScript; the
  Content-Security-Policy is unchanged (`test_assets.py`, `test_bundle.py`, `test_m12_stub.py`).
- **E2E plans and records** (slices 13–16): Tier 4 as one plan per engine, the GFN2 kill-and-resume
  E2E, the 13 single-unit HF-13 commands, the DFT TS1a_n refinement and the review bundle of all
  20 runs, summarised by the record's `g9`, `g10`, `g11`, `stalls` and `bundle` keys. The DFT
  TS refinement of the lowest UMA member of TS1a_n (M06-2X/6-31G(d), Cartesian d) gives ΔG‡ 17.00
  kcal/mol (1 M, 298.15 K) against 17.74 for Liu, Paton, Kim, Liang and Houk (*J. Am. Chem. Soc.*
  **2013**, *135*, 15642, DOI `10.1021/ja408437u`), inside the 10.7–24.7 window (`g9`; reported,
  not gated). The 13 HF-13 commands had no timeout and killed and recorded 2 stalls in 143
  samples, 225 s lost (`g11`, `stalls`).
- **References** (slice 01): README `### References` covers every paper eta uses, and
  `tests/unit/test_references.py` fails on an uncited DOI or an incomplete entry.
- **Publish gate export** (this slice): `tools/publish_scrub.py export` writes each bare
  placeholder (`<seat>`, `<home>`, `<queue-item>`, `<planning>`) in a code span, so GitHub shows
  it (`test_export_puts_every_bare_placeholder_in_a_code_span`). The v0.8.0 Draft PRD and Red Team
  report are exported to `docs/prd/v0.8.0/design/`.
- **The verdict generator** (this slice): `tests/e2e/acceptance_record_v080.py verdict` adds the
  `verdict` key to the record from the evidence of the verdict runs, and refuses on a non-zero
  exit, a failure, an error, a skip in Tier X or the E2E acceptance run, or a junit that disagrees
  with its log (`tests/e2e/test_acceptance_record_v080.py`).

### Changed
- **Version 0.8.0** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock`
  (`tests/unit/test_identity.py`, `tests/unit/test_package.py`).
- **`GeometricOptimizer()` now runs geomeTRIC in a watched worker process** (`process="worker"`,
  4 BLAS threads); `process="inline"` remains. Converged geometries and energies can differ from
  v0.7.1's inline runs at the host's BLAS threads: a soft constrained case can reach a different
  minimum (that dependence existed before, and no key records it). Measured in slice 05's audit,
  RDKit UFF, a constrained dihedral (T1): inline at 20 threads took 98 engine calls and the
  4-thread worker 128, final geometries 2.51 Å apart, energy 0.015977 against 0.022438 Eh
  (6.5 mEh); at equal thread counts the two are byte-equal. Stage keys and caches are unchanged,
  so a store may hold both kinds of row under one key: `worker_blas_threads` in a result's options
  marks a worker row and an inline row has none
  (`test_r56_worker_rows_are_marked_with_their_threads`).
- **The in-process wall-time guard of the pre-relaxation is removed** (`deadline`,
  `effective_budget_s`; v0.7.1 known issue R41). The worker's watchdog bounds a stall. A stalled
  pre-relaxation excludes the sample as `pre_relax_failed:OptimizerStallError`
  (`TSEnsembleRun.stalls`) and counts toward `max_pre_relax_timeouts` with old
  `PreRelaxTimeout` rows; a stalled graft pre-relaxation stops the node
  `graft_pre_relax_stall`; a stalled species optimization drops the conformer `optimizer_stall`;
  a dead worker stops the node `optimizer_worker_died`. None of these writes a store row, so a
  rerun retries them. Old cached `PreRelaxTimeout` rows still replay; `PreRelaxTimeout` still
  imports. `pre_relax_budget_s` is ignored and, when set to anything but its default or `None`,
  warns `DeprecationWarning`; it will be removed.
- **GPU KS Hessian routing is keyed on `cartesian_basis`** (`gpu_ks_hessian_class` returns a
  5-tuple). Spherical routes are unchanged. A `cartesian_basis=True` KS Hessian is analytic only
  for the one recorded class (RKS, no solvent, no ECP, grids 3; measured at M06-2X/6-31G(d),
  1.21e-4 Eh/Bohr² against an approved 2e-4 limit) and is otherwise a finite difference of GPU
  analytic gradients. The class does not include the functional or basis set. No stage key changes
  (`tests/unit/engines/test_gpu_hessian_record.py`).
- **A second functional was measured for the Cartesian-d class**: B3LYP/6-31G(d) on the same
  geometry differs from FD by 3.13e-5 Eh/Bohr², within the default 1e-4 (no limit of its own). The
  class stays open to all functionals; the support record holds both measurements.

### Fixed
v0.7.1 known issues that v0.8.0 fixed (each is removed from Known issues below):
- **HF-13** (geomeTRIC stalling inside the black box, 3 of 13 UMA TS1b_x graft runs in v0.6.0): the
  out-of-process worker kills and records a stall; 13 single-unit commands had no timeout
  (`test_geometric_worker.py`, record keys `g11`, `stalls`).
- **geomeTRIC edge cases under a deadline** (R41, a leaked temporary directory and a partly marked
  step): the deadline is removed (`test_deadline.py`, `test_cure_adoption.py`).
- **`run_selectivity` and priority-2 TS nodes** (R35): the scheduler owns the join and runs them
  (`test_scheduler.py`).
- **The GPU analytic Hessian for `cartesian_basis=True`** was routed by a class measured without
  that option: the class now carries it (`test_gpu_hessian_record.py`).
- **Two E2E items** (`tests/e2e/v070.py` `checked_record_text` now writes and reads an infinite
  ratio as `"Infinity"`; the `GFN2_REPORT_ONLY_FIXTURE` line is back under its docstring), slice
  13.
- **README `cartesian_basis` line** said the GPU Hessian class did not include `cartesian_basis`;
  it does since slice 04 (ADR-0072), and the line is corrected.

### Known issues
- **eta's finite-difference Hessian takes gradients without grid response** (v0.8.0 resolve PM4):
  at M06-2X/6-31G(d) Cartesian d it differs from the analytic Hessian by 2.5e-3 Eh/Bohr² and the
  imaginary frequency by 5.3 cm⁻¹. This path is used for every Cartesian-d class that is not
  recorded.
- **The stalled-conformer retry** is kept as it is (TJ, Phase 3 Part C); it is documented in
  v0.9.0.
- **The GFN2 unmapped-endo Tier 4 run excludes one sample** as
  `pre_relax_failed:CoreDisplacementError` where v0.6.0 had `ts_search_failed:no_reaction_mode`.
  Members and energies are equal; it is not attributed to the thread count, because no bounded
  value moved it. TJ accepted it as reported (Phase 3 A3).
- **Carried from v0.7.1, deferred** (mission §5 "Carry-forwards"):
  - the integration policy scanner does not catch `builtins.getattr`, objects returned by eta
    calls, non-constant names or other patcher routes (R44), and `_ts_recipe` and `_member_gates`
    stay in `tests/integration/test_seams_ts_gfn2.py` rather than `conftest.py`;
  - multi-site forming bonds: a later site can delete an earlier site's forming-bond or core atom;
  - `+` in a library entry id can collide joined candidate ids;
  - the `mace` environment guard restores nothing if `mace` was already imported, and covers the
    `import mace` line only (R14; `mlip-mace` and `mlip-uma` stay separate environments);
  - `PLAN_VERSIONS` in `tests/unit/test_identity.py` lacks v0.10.x (needed before the first
    v0.10.x release);
  - the review page's red frequency-failure box is unchanged (TJ's call);
  - `PotentialResult` is not strict about floats and is frozen only shallowly (kept for the v1.0
    API-freeze review, R15).

## [0.7.1] - 2026-11-27

A quality point release: no new features, CPU only (RDKit UFF and GFN2 xtb in the new tests; no
GPU, UMA, MACE or PySCF run). The release record is `docs/prd/v0.7.1/QUALITY_RESULT.json`, written
by `tools/quality_record_v071.py` from the verdict runs and the committed `seam_breaks.json` files.
Each claim below names its test and its record key. Where only one of these exists it names that:
a known issue with no test and the removal result cite their record key, a lore claim its node id,
and an added tool or test file its path.

### Added
- **Integration suite** (`tests/integration/`), with real modules on both sides of each seam and a
  policy test (`test_integration_policy.py`) that forbids mocks and silent skips. Tier O
  (`test_seams_offline.py`, RDKit UFF) runs in the default suite; Tier X (`test_seams_ts_gfn2.py`, `test_seams_selectivity_gfn2.py`, CPU GFN2
  xtb) runs with `-m "integration and xtb"`. A named source break made each seam test fail
  (`integration_tests`, `suites.default`, `suites.integration_x`).
- **Per-sample stage keys** (TJ Q-71a A): `eta_rxncat.orchestrator.SampleKeys` and
  `TSEnsembleRun.samples` (`test_sample_keys_name_every_samples_rows`,
  `test_a_cached_run_records_the_same_sample_keys`,
  `test_tx2_ensemble_sampler_relax_and_store`, `integration_tests`). `tests/e2e/v070.py` keeps
  three private eta imports (`_PreRelax` and `_digest` for call attribution, `_canonical_smiles` for reactant specs),
  each listed with its reason in slice 03's proof, as that slice's requirement 2 allows. Mission goal
  G4 words this as no private import; it is judged by the slice's wording.
- `tools/engine_reachable.py` (the dead-code exclusion set; `dead_code`), a stale-reference scan
  (`tests/unit/test_doc_refs.py`, `suites.default`) and `tools/quality_record_v071.py`
  (`suites.default`).

### Changed
- **Version 0.7.1** in `pyproject.toml`, `src/eta_rxncat/__init__.py` and `uv.lock` (slice 09). A
  point release takes its `X.Y.0` roadmap position
  (`test_version_identity_point_release_readme_passes`, `version`).
- ADR-0053's reader claim is narrowed by the PROPOSED node ADR-0066, which supersedes it, pending
  TJ's approval (slice 08).

### Fixed
- t3 writes the xtb `gated_on` text of the v0.5.0 acceptance record
  (`test_gated_on_text_equals_the_record`, `known_issues` R10).
- The test-policy skip scanner now sees import aliases, decorators, defaults and class bases, and a
  teardown skip fails an acceptance run (`test_module_level_skip_scanner`,
  `test_teardown_skip_fails_under_acceptance`, `known_issues` R11).
- `ArtifactStore(open_timeout_s=math.inf)` means no deadline, and a `bool` or non-real value raises
  `TypeError` (`test_infinite_open_timeout_waits_for_a_held_lock`,
  `test_open_timeout_must_be_a_real_number`, `known_issues` R13/R29).
- Importing `mace` restores `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD`
  (`test_importing_mace_leaves_the_torch_env_as_it_was`, `known_issues` R14).
- The licence gate labels a bare "BSD" licence "BSD (variant not stated)"
  (`test_bare_bsd_passes_with_the_label`, `known_issues` R28).
- A run record with an infinite selectivity ratio writes `"Infinity"` and reads back (TJ Q-71b A;
  `test_an_infinite_ratio_round_trips_as_the_string_infinity`, `known_issues` R38).
- The wheel test builds offline (`test_the_wheel_build_is_offline`, `known_issues` R39).
- The review bundle's host-data scan skips only the byte-pinned vendored files
  (`test_the_host_data_scan_skips_the_pinned_3dmol_file`, `known_issues` R40).

### Removed
- Nothing. The scripted dead-code pass (R17, R31) found no symbol meeting all four removal
  conditions (`dead_code.removed` is empty; `dead_code.kept` lists the candidates).

### Known issues
- `PotentialResult` is not strict about floats and is frozen only shallowly. This is kept for the
  v1.0 API-freeze review (R15, `known_issues`).
- **HF-13 (carried).** geomeTRIC's pre-relax can still stall inside the black box. The guard bounds
  the stall; the out-of-process cure is v0.8.0
  (`test_a_stalled_loop_is_interrupted_near_the_budget`,
  `test_a_stalled_pre_relax_is_excluded_and_the_ensemble_continues`, `known_issues`).
- **Multi-site forming bonds** (deferred: an enumerator behaviour change no shipped plan exercises).
  A later site can delete an earlier site's forming-bond or core atom (`known_issues`).
- **`+` in library entry ids** can collide joined candidate ids (deferred: the fix changes the
  `EnumerationPlan` contract; no shipped id contains `+`; `known_issues`).
- `run_selectivity` runs only priority-1 pathways, while the v0.7.0 plan's TS nodes are priority 2
  (deferred to v0.8.0's scheduler, which owns the join; `known_issues` R35).
- **geomeTRIC edge cases** (deferred to v0.8.0's out-of-process geomeTRIC; R41): a deadline inside
  temporary-directory cleanup can leak one directory, and one inside step marking can leave a step
  partly marked (`known_issues` R41).
- The review page's red frequency-failure box is unchanged (deferred: TJ's call; `known_issues`).
- The `mace` environment guard (R14) restores nothing if `mace` was already imported in the process,
  and covers the `import mace` line only (`test_importing_mace_leaves_the_torch_env_as_it_was`,
  `known_issues`).
- With `cartesian_basis=True` on CUDA, the PySCF engine can take the GPU analytic Hessian path for a
  class whose support record was measured without that option (slice 08; no GPU run in this release;
  `known_issues`).
- `tests/e2e/v070.py` `checked_record_text` still refuses an infinite ratio, and its docstring still
  says it would be written as `null` (slice 07 QA; `known_issues`).
- In `tests/e2e/t3.py` the `GFN2_REPORT_ONLY_FIXTURE` line separates
  `ENERGY_SOURCE_BOUND_KCAL_MOL` from its docstring (slice 06 QA; `known_issues`).
- The integration policy scanner does not catch `builtins.getattr`, objects returned by eta calls,
  non-constant module names or patchers passed by other routes (slice 06 QA; `known_issues` R44).

## [0.7.0] - 2026-11-27

**Acceptance** (`docs/prd/v0.7.0/ACCEPTANCE_RESULT.json`, verdict `pass`, `verdict_reasons` empty,
derived by `tests/e2e/acceptance_record_v070.py`): default suite `uv run pytest` 2690 passed,
0 failed, 196 deselected, exit 0. The selectivity scores are report-only (ΔΔG‡ kcal/mol, % de):
ethyl UMA 4.57 / 99.91, ethyl GFN2 3.93 / 99.74, n-propyl UMA 4.97 / 99.95, n-propyl GFN2 4.23 /
99.84.

### Added
- **Library enumeration** (`eta_rxncat.mapping`). Each library entry is grafted onto each declared
  (node, template) pair with eta's `graft`, on one site or on several (a Cartesian product with a
  cap). Entries carry declared `charge_delta` and multiplicity, with parity refused when wrong. A
  refused graft is recorded with its reason rather than skipped.
- **Ranked template fallback** (`eta_rxncat.mapping`, `eta_rxncat.conformers`). A node's templates
  are tried in declared rank order. At run time the TS ensemble runner falls through to the next
  template only when a seed fails TS validation, and only on the R4 allow-list. An `EngineError`
  still propagates (TJ Q-A1 B).
- **Seed geometry checks** (slice 15). A start geometry with a pair three or more bonds apart
  closer than 1.3 × the sum of covalent radii is rejected as `seed_clash` before any engine call.
  The sample is recorded and not replaced (TJ Q-R7a A and Q-R7b A). `bond_changed:pre_relax` and
  `bond_changed:ts` record a topology change at those stages.
- **Optimization frames** are stored as payload (ADR-0053). Geometry frames from geomeTRIC and
  P-RFO appear in success and failure payloads. Stores are forward-only: a row written before this
  release reads as "no trajectory stored".
- **Run-data contract.** `RunData` is the one public JSON contract (`schema_version` 1). The review
  page renders it.
- **Offline review bundle** (`eta-rxncat review-bundle --record <run.runrecord.json> --store <run.sqlite> --out <dir>`).
  It is a static HTML page with a content security policy, opens by double-click, and needs no
  server or network. The 3Dmol.js 2.5.5 viewer (BSD-3) is a vendored output asset that no Python
  module imports.
- **Review site dispositions** (slice 16). Every row is labelled used or not used, with its reason.
  Each TS shows its identity numbers, and a banner marks an identity failure.
- **E2E acceptance on GFN2 and UMA.** Ethyl and n-propyl on TS1a_n, endo and exo, as a single-site
  enumeration. Three fallback constructs: graft-time fallback on GFN2, and run-time fallback on GFN2
  and UMA. The mechanics gates are the pass criteria; ΔΔG‡ per R is report-only.

### Changed
- **Version 0.7.0** in `pyproject.toml`, `src/eta_rxncat/__init__.py`, and `uv.lock` (slice 14).
- The HF-13 guard keeps its 600 s base and ADR-0024. Its budget now scales with host load up to a
  cap (R7, slice 05). The out-of-process cure is v0.8.0 (TJ Q-A2 A).

### Fixed
- v0.5.0 `ACCEPTANCE_RESULT.json` text only: the xtb `gated_on` of n4, ts1a_n, ts1b_n and ts3a now names the R32 identity core, and TS4a reads report-only (TJ advisor row 1b51c1b3, 2026-11-26). No value, verdict or hash changed.
- geomeTRIC runs each call in a per-run temp directory (R8, slice 06), so it no longer writes
  `HT.v_*.txt` mode files into the working directory. This closes the v0.6.0 known issue of the
  same name.

### Phase 3 (TJ)
- The first promotion was `9fdba68`. TJ's two findings on it were ethyl sample `1f64216a4471` (its
  start geometry put ethyl H21 0.438 Å from diene C4) and pre-push minimum `071c077d750a`. They led
  to replan 7 (slices 15–18).
- The re-review and re-promotion is `ef9225e`: 30 candidate files, promoted by TJ's answer "A".
  The new review bundle shows sample 6 as `excluded: seed_clash` and the minimum as
  `superseded by push`. TJ on the re-review site: "eta v0.7.0: the website review looks great".

### Known issues
- **HF-13 (carried from v0.6.0).** geomeTRIC's pre-relax can still stall inside the black box. The
  guard bounds the stall, and the out-of-process cure is v0.8.0. Slice 11's UMA ethyl exo run hit
  one `PreRelaxTimeout` at 600.005 s (load1 7.58; the stall cap of 2 was not reached). Slice 17's
  rerun has 0 stalls: the stalled sample (index 1, `fragment_embed:0`) is now rejected as
  `seed_clash` before any engine call (lead check of the slice 17 rerun record against `9fdba68`).
- **Multi-site forming bonds.** A later site can delete an earlier site's forming-bond or core atom,
  and each record validates only its own bonds (slice 04 QA, item b). The E2E is one site, so it
  does not exercise this.
- **Run records with `ratio = inf`.** `RunRecord.model_dump_json` writes `ratio` as null, and
  `model_validate_json` then fails. RunData exports ddG and never the ratio, so the bundle is not
  affected (slice 07 QA). The related store item is v0.7.1 R13.

## [0.6.0] - 2026-11-26

### Added
- **Selectivity between competing pathways** (`eta_rxncat.orchestrator`, `selectivity.py`). A
  pathway's free energy is a Boltzmann sum over its validated, deduplicated TS ensemble, and
  `score_selectivity` reports the multi-pathway ΔΔG‡ and a % de (the ee form is refused over
  multi-member ensembles, `SelectivityInputError`). A ratio overflow returns +inf rather than
  raising (R27).
- **Per-pathway pruning** (`PathwayPruningRule` in `core`, beside the existing `PruningRule`). It
  prunes a minor pathway's priority ≥ 2 nodes when its ΔΔG‡ exceeds a threshold. There is no
  library default. TJ's 1.5 kcal/mol rule is set in the Tier 4 mapped fixture (Q2 A, R7). The
  older global `skip_remaining_nodes` is not used.
- **TS conformer ensembles** (`eta_rxncat.conformers`). The TS sampler freezes the forming core
  and samples the rest. Each sample is re-optimised with P-RFO, deduplicated, and its member
  energies are combined into one Boltzmann sum. Each member carries a degeneracy.
- **Per-fragment TS embedding.** The sampler embeds each fragment with ETKDGv3, then applies a
  seeded perturbation to the non-core atoms. It replaces the draft's coordMap embedding, which
  failed by measurement (R16, HF-4).
- **HF-13 pre-relax wall-time guard.** The geomeTRIC pre-relaxation has a 600 s budget. On
  expiry it raises `PreRelaxTimeout`, which is recorded as an exclusion with its reason rather
  than a silent skip (ADR-0048, PROPOSED).
- **Tier 4 inputs and acceptance** (`tests/e2e/test_t4_*.py`). Unmapped
  and mapped endo/exo pairs run on GFN2 and UMA, with TJ's flexible alkyl series on TS1a_n (R =
  ethyl, n-propyl, n-butyl) checking mechanics only.
- **Phase 3 (TJ):** the ten v0.6.0 candidates are promoted to `tests/fixtures/v0.6.0/` in
  `6fce509`, with TJ's regression bounds (R31): |ΔE_TS| ≤ 1e-5 Eh, heavy-atom RMSD ≤ 0.01 Å,
  |ΔΔG‡| ≤ 0.01 kcal/mol on GFN2 and ≤ 0.75 kcal/mol on UMA.
- **v0.6.0 acceptance** (`docs/prd/v0.6.0/ACCEPTANCE_RESULT.json`, verdict `pass`, run
  2026-11-26 at `b67214b`, on an NVIDIA GeForce RTX 5060 Ti with UMA `uma-s-1p2p1` (fairchem
  2.26.0) on CUDA and xtb 6.8.0 on the CPU):
  - default suite: 2212 passed, 0 skipped, 0 failed, 180 deselected, exit 0; every acceptance
    command exits 0;
  - the acceptance run's ΔΔG‡ for each pair and recipe, kcal/mol: GFN2 unmapped endo/exo 3.98,
    GFN2 mapped 1.75 (exo pruned by the 1.5 rule); UMA unmapped 4.60, UMA mapped 1.41 (computed);
  - reproducibility over three fresh-store runs, all within TJ's bounds: GFN2 repeats exactly;
    the largest UMA |ΔΔG‡| between runs is 2.3e-4 kcal/mol (mapped) and 4.6e-5 kcal/mol
    (unmapped).

### Changed
- **Engine errors in a TS search:** an xtb `EngineError` (such as exit 128) now ends the search
  as a cached `failed_reason` instead of escaping `run_transition_state`. This closes the
  v0.5.0 known issue of the same name (slice 03).

### Known issues
- **The Tier 4 Liu TSs converge to one member per pathway (HF-10).** The multi-member Boltzmann
  sum is proven by unit tests and by the flexible alkyl series, not by the Liu systems.
- **HF-13: geomeTRIC's pre-relax can stall inside the black box.** The 600 s guard bounds the
  stall and fired in real runs. On a loaded host it also fired for GFN2 (slice 12 audit), and a
  GFN2 unmapped endo and n-butyl now show a `PreRelaxTimeout` that the fixtures lack. The budget
  is sensitive to host load and a member can be cut. Planned for v0.7.0.
- **geomeTRIC writes `HT.v_*.txt` mode files into the current working directory.** The lead
  removed the files written during the slice 12 run from the repo root. A v0.7.0 fix is planned.
- **The mapped pair misses ADR-0040's margin.** Its UMA ΔΔG‡ margin is −0.09 against 1.0
  kcal/mol (slice 10, G6). This is reported, not a failure.
- **The pruning rule straddles its threshold.** On GFN2 the mapped exo is pruned (ΔΔG‡ +1.75
  kcal/mol); on UMA the same branch is computed (+1.41 kcal/mol). The 1.5 kcal/mol cut is
  TJ's choice, and the two recipes fall on opposite sides of it.
- **ADR-0048 is PROPOSED and stale since slice 13.** It awaits TJ's lore review at the version
  end, as do the other proposed ADRs.

## [0.5.0] - 2026-11-24

### Added
- **Transition-state contracts** (`eta_rxncat.core`, `core/ts_models.py`): `FormingBond`,
  `TSStep`, `TSSearchResult`, `TSValidationOptions`, `TSValidation` and `TransitionStateRecord`,
  frozen and strict like the other core models, with the validator's named reasons in
  `TS_VALIDATION_REASONS`. `OptimizerIdentity.name` now accepts `prfo` beside `geometric`, and the
  stage kinds gain `ts_opt`. The additions are new types; existing models and keys are unchanged.
- **P-RFO transition-state search** (`eta_rxncat.optimize`): `PRFOOptimizer` behind a new
  `TransitionStateOptimizer` interface, in Cartesian coordinates, numpy only. It is a clean-room
  implementation from Banerjee et al. 1985, Baker 1986 and Bofill 1994 and the mission spec; no
  code from the v0.5.0 starter or any other optimizer was used (TJ A1).
  - The maximised mode is the one with the largest overlap with the forming bonds, not the
    lowest mode. Rigid translations and rotations are projected out.
  - λ is solved by bracketed bisection/Newton to |Δλ| ≤ 1e-12; no offset is added to a step
    denominator.
  - Trust radius 0.10 Bohr within [0.001, 0.30], with step acceptance by the energy ratio; a
    rejected step reverts, shrinks the trust radius and refreshes the Hessian exactly.
  - Bofill Hessian updates between exact refreshes (every 5 accepted steps). When the secant
    condition already holds (r = 0) or the step is zero, the update returns the symmetrised
    Hessian before any division (R29).
  - Convergence needs all four criteria: max |g| ≤ 4.5e-4 and RMS g ≤ 3.0e-4 Eh/Bohr, max step
    ≤ 1.8e-3 and RMS step ≤ 1.2e-3 Bohr.
  - A failed search raises `TSSearchFailedError` with a named reason (`max_steps` at 100 steps,
    `too_many_rejections`, `mode_lost`).
- **Active-core frequency validator** (`eta_rxncat.thermo.validate_transition_state`), TJ A2:
  exactly one mode below −20 cm⁻¹, that mode below −50 cm⁻¹, and a mass-weighted active-core
  kinetic-energy fraction ≥ 0.60, always checked. TS identity is measured on the imaginary mode:
  forming-stretch overlap ≥ 0.50, both forming bonds in phase, and each forming distance in
  [1.90, 2.90] Å. Perceived connectivity is recorded, never gated. Unusable inputs raise
  `TSValidationInputError`; an unknown element has no default mass.
- **TS thermochemistry** (`ts_thermochemistry`): the quasi-RRHO of the minimum path with the one
  imaginary mode excluded, and the symmetry number taken from the TS's perceived bond graph
  (`rotational_symmetry_number_from_bonds`), with no TS degeneracy (TJ Q-TJ2 A).
- **TS runner and barrier** (`eta_rxncat.orchestrator`): `run_transition_state` runs the cached
  `ts_opt` stage, then computes the final Hessian in the cached `frequency` stage and validates
  with it (P-RFO returns no Hessian). `activation_free_energy` gives ΔG‡ at 1 M and at 1 atm
  from `BarrierSpec`/`BarrierEnergies`.
- **PySCF `cartesian_basis` option** on `pyscf_gpu_cpu` (default off). It reproduces Gaussian's
  6D default for Pople 6-31G-family bases. It enters the resolved stage and its key only when
  true, so every existing PySCF key is byte-identical (ADR-0041, TJ "A: key only when on").
- **Tier 3 inputs** (`tests/e2e/data/e2e5/`): five literature transition states, TS1a_n and
  TS1b_n (mapped), TS3a, TS4a (mapped by two grafts) from Liu et al., *J. Am. Chem. Soc.* 2013,
  135, 15642, and N4 from Paton et al., *Angew. Chem. Int. Ed.* 2011, 50, 10366, with their
  reactants and sha256 provenance in `SOURCES.md`. Through eta's PySCF engine (M06-2X/6-31G(d),
  `cartesian_basis=True`, `grids_level=4`) the six files with a printed electronic energy
  reproduce Liu's within 1e-4 Eh (largest |ΔE| 8.25e-5 Eh, 3-dimethyltetrazine). TJ confirmed
  the transcriptions.
- **v0.5.0 acceptance** (`docs/prd/v0.5.0/ACCEPTANCE_RESULT.json`, verdict `pass`, run
  2026-11-24 at `b2046ca`). It ran on an NVIDIA GeForce RTX 5060 Ti, with UMA `uma-s-1p2p1`
  (fairchem 2.26.0) on CUDA and xtb 6.8.0 on the CPU:
  - default suite: 1794 passed, 0 skipped; all 13 acceptance commands exit 0;
  - UMA: all five TSs pass every gate (convergence, one imaginary mode, active core, TS
    identity, TJ's ΔG‡(1 M) window, conservation, cache reuse on a second run), and
    ΔG‡(TS4a) < ΔG‡(TS3a). ΔG‡(1 M), kcal/mol: TS1a_n 19.58, TS1b_n 29.09, TS3a 22.20, TS4a
    14.60, N4 26.61;
  - GFN2: TS1a_n, TS1b_n, TS3a and N4 pass convergence, the mode count and the identity core
    (overlap ≥ 0.50, in phase, KE ≥ 0.60). The forming-distance window, ΔG‡ and the ordering are
    reported. TS4a is report-only (TJ Q-TJ4 A);
  - regression against the fixtures TJ promoted, all within TJ's bounds (|ΔE_TS| ≤ 1e-5 Eh,
    heavy-atom RMSD ≤ 0.01 Å, |ΔΔG‡(1 M)| ≤ 0.75 kcal/mol on UMA and ≤ 0.01 on GFN2): the four
    gated GFN2 cases are exact; the largest UMA |ΔΔG‡| is 0.028 kcal/mol (TS3a);
  - geomeTRIC `--transition` black-box cross-check, reported and not gated: all 10 case × recipe
    runs converged; 8 pass eta's validator at geomeTRIC's TS (heavy-atom RMSD to eta's TS ≤ 6e-4
    Å); GFN2 TS3a and GFN2 TS4a do not.
- **Phase 3 (TJ)**: the 11 candidates promoted to `tests/fixtures/v0.5.0/` in `ccacac5`, with the
  regression bounds above (mission R33, "A: 0.75 all (Recommended)").
- **Records**: proposed ADR-0033 to ADR-0041 (awaiting approval), and the v0.5.0 starter
  discrepancy register `docs/prd/v0.5.0/DISCREPANCIES.md`. PD-009 in
  `docs/prd/PLAN_DISCREPANCIES.md` is decided.

### Changed
- **Thermochemistry**: `thermochemistry` and `ts_thermochemistry` share one body after the
  symmetry number, which the first takes from a SMILES and the second from a bond graph.
- **Development toolchain**: the Hypergraph Agentic Coding Framework was upgraded to v0.6.3
  (`0d2a8d3`). The package and its dependencies did not change.
- **README**: the v0.5.0 acceptance claims, derived from the record and enforced by tests; the
  Roadmap lists v0.5.0 as built.
- **Version** 0.5.0, bumped by slice 13 only on the verdict pass.

### Known issues
- **GFN2 finds no reaction TS for TS4a.** From the grafted, pre-relaxed start the search stops at
  `max_steps` (100). At 300 steps it converges to a wrong saddle, and from Liu's TS4a xtb exits
  with code 128 mid-search. TS4a on GFN2 is report-only (TJ Q-TJ4 A, R32).
- **An xtb crash escapes `run_transition_state`.** An `EngineError` (such as xtb exit 128) inside
  a TS search propagates instead of becoming a cached `failed_reason`. The acceptance test catches
  it for GFN2 TS4a only. A v0.6.0+ robustness item, not built.
- **UMA ΔG‡ is not bitwise reproducible on CUDA (float32).** Over three fresh-store runs the
  largest spread was 0.035 kcal/mol in the record and 0.074 kcal/mol in the slice 12 audit's
  runs, both on TS3a. UMA TS energies (≤ 4.4e-8 Eh) and geometries (≤ 2.4e-5 Å) reproduce far
  more tightly. This is why TJ's UMA ΔΔG‡ bound is 0.75 kcal/mol.
- **UMA TS4a ΔG‡(1 M) is 14.600 kcal/mol** against the window's upper edge of 14.7, about 0.10
  kcal/mol inside.
- **geomeTRIC cross-check:**
  - On GFN2 TS3a geomeTRIC converges to a soft saddle that is not the reaction's (about
    −37 cm⁻¹, forming overlap 0.0), while eta's GFN2 TS3a passes the identity core.
  - The Hessian seed is given in Eh/Bohr²; `geometric-optimize --help` states the file format
    but no units, so the units are an assumption.
  - geomeTRIC 1.1.1's "BSD 3-clause Non-AI" licence is an open question with TJ. It runs only as
    a CLI subprocess in an acceptance venv; nothing in `src/` imports it.
- **Full-atom RMSDs to the literature TSs are inflated by H and CF3 labelling under the atom
  map** (TS1b_n about 0.55 Å, TS4a about 1.11 Å). The forming-core RMSD on UMA is at most
  0.037 Å.
- **The tightest PySCF transcription margin** is 3-dimethyltetrazine at −8.25e-5 Eh against the
  1e-4 Eh bound (`grids_level=4`). `cartesian_basis` makes every shell Cartesian, so it matches
  Gaussian only for d-only Pople bases at 6D (R30).
- **ADR-0001 to ADR-0041 are PROPOSED.** ADR-0032 still says 1e-8 Å for the core-freeze bound
  (measured 1e-6 Å, R26).
- **Carried forward, still true:** `import mace` sets `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` for the
  whole process; a non-deterministic engine failure stays cached until `invalidate` (R50);
  UMA results carry GPU noise; the graph YAML format is still provisional (TJ Q-E3).

## [0.4.0] - 2026-11-23

### Added
- **Graft contracts** (`eta_rxncat.core`): `GraftSpec`, `GraftResult`, `CloseContact` and
  `JunctionVolume`, in `core/mapping_models.py`. They are frozen and strict, with units in their
  names. `GraftSpec` combines the ADR-0005 `AtomMappingSpec` (keep, delete, alignment) with
  ordered `fragment_alignment` pairs, an optional `fragment_delete` list, an optional
  `constrained_core`, and an explicit product charge and multiplicity. A non-empty `anchors` list
  is refused. `eta_rxncat.core` still imports no numpy or RDKit.
- **Conserved-core mapper** (`eta_rxncat.mapping`), a new MIT package that depends only on numpy at
  import:
  - `superpose`: Horn (1987) quaternion superposition of ordered atom pairs. It always gives a
    proper rotation (det R = +1). The RMSD comes from the residuals, and optional weights are
    accepted. Fewer than three pairs, a collinear pair set, or a rotation that is not unique
    raises `AlignmentError`. `pair_set_shape` reports how far the pair set is from a line and
    from a plane.
  - `graft`: ordered atom surgery. The product lists the kept template atoms in keep order, with
    their coordinates copied bit for bit, then the fragment atoms that are neither paired nor
    deleted, in ascending order. Paired fragment atoms are always dropped. The product charge and
    multiplicity come from the spec and are never inferred. Active atoms and the core are
    re-indexed. Two atoms closer than 0.5 Å raise `GraftClashError`. Close contacts are recorded,
    using RDKit covalent radii × 1.3 over pairs that are not source-graph bonds, as are the
    junction signed volumes (handedness across each new bond) and a planar-pair-set flag.
    `index_map` names each product atom's source.
  - `relax_constrained_core`: a pre-relaxation with the core frozen, through the v0.3.0
    `Optimizer` (`frozen_atom_indices`, never a dihedral constraint). If a core atom moves more
    than 1e-6 Å, it raises `CoreDisplacementError`. The result is a TS guess, not a minimum.
  - `report`: `perceive_bonds` (RDKit `DetermineConnectivity`, imported lazily),
    `covalent_radius_angstrom`, `core_rmsd_angstrom` and `junction_volumes`.
  - Typed errors under `MappingError`.
- **Clean-room test vectors** (`tests/unit/mapping/data/cleanroom_nmap/`): seven checker-approved
  vectors, with their provenance. Vectors 01–05 and 07 (adapted to eta's conventions) reproduce
  at 1e-6 Å, and vector 06 (degenerate pairs) is refused. Alignment also agrees with an
  independent SVD Kabsch, written in the test file, within 1e-10 Å on 1000 random sets.
- **Fixture M1** (`tests/e2e/`): TJ's mapping, which grafts cyclobutene onto Liu's endo TS1a_n to
  make a TS1b_n guess and compares it with Liu's own TS1b_n (DOI 10.1021/ja408437u). The three
  XYZ files are byte-identical copies with sha256 provenance. The graft → TS1b_n atom map comes
  from a stated rule (the lexicographically smallest of the 32 element-preserving graph
  isomorphisms) and never from minimising an RMSD. Tier-D checks run in the default suite. The
  xtb and UMA pre-relaxations run under the `e2e` marker. The fixtures TJ promoted are in
  `tests/fixtures/v0.4.0/`.
- **v0.4.0 acceptance** (`docs/prd/v0.4.0/ACCEPTANCE_RESULT.json`, verdict `pass`, run
  2026-11-23 at `2dbc3ec`). It ran on an NVIDIA GeForce RTX 5060 Ti, with UMA `uma-s-1p2p1`
  (fairchem 2.26.0) on CUDA and xtb 6.8.0 on the CPU:
  - default suite: 1433 passed, 0 skipped; clean-room vector tests: 65 passed;
  - M1 graft: forming-core RMSD to TS1b_n 0.0498 Å (bound 0.10); regression against the
    promoted graft 0.0 Å (bound 1e-10); TJ confirmed the atom map by promoting the graft;
  - M1 pre-relaxation, on both recipes: converged in 17 steps; core held to 4.19e-8 Å (xtb) and
    3.54e-8 Å (UMA), bound 1e-6; perceived connectivity equal to TS1b_n's; junction signs
    nonzero and equal to TS1b_n's (+1, −1);
  - relaxed regression against the promoted fixtures: xtb |ΔE| 0.0 Eh and heavy-atom RMSD
    4.5e-17 Å; UMA |ΔE| 2.2e-8 Eh and 7.7e-8 Å (bounds 1e-5 Eh and 0.01 Å).
- **Records**: proposed ADR-0028 to ADR-0032 (awaiting approval), and the v0.4.0 starter
  discrepancy register `docs/prd/v0.4.0/DISCREPANCIES.md` (DV-01 to DV-10 and CR-01 to CR-15, all
  closed at release). PD-008 in `docs/prd/PLAN_DISCREPANCIES.md` is decided.

### Changed
- **Clean-room provenance.** `eta_rxncat.mapping` was written from an approved behaviour
  specification and the mission's own spec. No code from `nMap` or the v0.4.0 starter was used.
  TJ chose the clean room because the original code's copyright is shared with Oregon State
  University, his advisor and his co-authors.
- **Development toolchain**: the Hypergraph Coding Agent Framework was upgraded to v0.6.2
  (`c3506e6`). The package and its dependencies did not change.
- **README**: the mapper features and the v0.4.0 acceptance claims, derived from the record and
  enforced by tests; the Roadmap lists v0.4.0 as built.

### Known issues
- **The core-freeze bound is 1e-6 Å, not 1e-8 Å.** geomeTRIC's `$freeze` holds frozen atoms to
  about 1e-8–1e-7 Å, so the bound was set by measurement (mission R26). ADR-0032 still says
  1e-8 Å and is waiting for TJ's lore review.
- **The pure M1 graft has four close contacts by design**: two C…H at 1.12 Å and two C…C at
  1.96 Å. They are recorded, not refused (TJ P1 A). The pre-relaxation is gated on TS1b_n's
  connectivity instead.
- **Junction handedness cannot be determined on a planar pair set.** On the pure M1 graft both
  junction volumes are about −0.0006 Å³ (sign 0), which is reported. The sign check is applied
  to the relaxed structures.
- **Clean-room vector 07 is odd-electron.** Its request's multiplicity 1 is not a valid state.
  The eta-adapted test uses multiplicity 2, which does not change the coordinates or the order.
- **Lax `JunctionVolume` fields.** `sign` accepts `True` and `1.0` as 1, and
  `signed_volume_angstrom3` accepts `True`. This is the same Pydantic laxness as
  `PotentialResult`.
- **UMA results vary slightly from run to run** because of GPU noise (|ΔE| about 1e-8 Eh, heavy-atom
  RMSD about 1e-7 Å). Both are far inside the regression bounds.
- **The M1 YAML is provisional** until the YAML/JSON graph format is defined (TJ Q-E3).
  `GraftSpec` stands alone for now. From v0.8.0 the graph loader builds it from
  `TemplateGeometry.mapping`.
- **Scope.** R-group and ligand enumeration stays at v0.7.0 (TJ roadmap B). The Rh(I) (5+2)
  complexes are v1.x.
- **ADR-0001 to ADR-0032 are PROPOSED.**
- **Carried forward from 0.3.0, still true:**
  - `import mace` sets `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` for the whole process.
  - A non-deterministic engine failure stays cached until `invalidate` (R50).
  - The UMA cyclohexene boats sit at the dedup threshold, and UMA `dropped` reasons can swap
    between runs.
  - GFN2 is reported, not gated, and stays the default recipe until TJ decides.
  - `stability.py` pins private PySCF 2.15.1 / GPU4PySCF 1.9.2 internals. The VRAM estimate
    does not cover GPU Hessians.
  - `PotentialResult` is frozen only shallowly, and its float fields are lax.

## [0.3.0] - 2026-11-23

### Added
- **Core contracts** (`eta_rxncat.core`): `ThermoAnalysisOptions`, `ThermoResult`,
  `OptimizerIdentity`, `OptimizationResult`, `ConformerRecord` and `ConformerEnsemble`. They are
  frozen, strict and data-only. `eta_rxncat.core` still imports no numpy, RDKit or geomeTRIC.
- **Thermochemistry** (`eta_rxncat.thermo`): ideal-gas quasi-RRHO (Grimme 2012, ω₀ 100 cm⁻¹) at a
  1 M standard state from a Cartesian Hessian. It uses CODATA 2018 constants and Eckart-projected
  normal modes, in which every mode is kept and soft modes are listed. The rotational symmetry
  number comes from the geometry and capped graph automorphisms, and masses come from RDKit for
  Z 1–118. Boltzmann weights use log-sum-exp with degeneracies, without clipping.
  `check_ground_state` raises `NotAMinimumError` on an imaginary mode.
- **Optimizer interface** (`eta_rxncat.optimize`): `Optimizer`, `DihedralConstraint` and typed
  errors. `GeometricOptimizer` drives geomeTRIC 1.1.1's lower-level API, never `run_optimizer`.
  Each run uses a temporary directory and a sandboxed `geometric` logger. It records a recovery
  ladder: `tric`, then `tric_tight_trust`, then `cartesian`, or `hdlc` for a constrained run.
- **Conformers** (`eta_rxncat.conformers`): two-pass ETKDGv3 pools from a SMILES. The second pass
  runs without experimental torsion preferences, so the s-cis-side diene class is sampled.
  Stereo-checked seed geometries are accepted, and isotope labels are refused. Dedup is by
  proper-rotation RMSD over graph automorphisms, followed by an energy window, a per-conformer
  mirror degeneracy g and the ensemble build.
- **Single-species stage runner** (`eta_rxncat.orchestrator`): `run_species` caches each stage
  in the v0.1.0 artifact store: conformer search, optimisation, frequency and incremental single
  points. It counts engine calls and records per-stage metrics. It pushes along an imaginary mode
  at most once, then re-dedups the pushed conformer against the kept set.
  `run_constrained_point` gives a cached constrained optimisation. `reaction_free_energy` gives
  ΔE, ΔH, ΔG(1 atm) and ΔG(1 M), and the JSON report writer is deterministic.
- **End-to-end fixtures** (`tests/e2e/`, `e2e` marker): Human Fixture 1 (n-butane anti/gauche),
  Human Fixture 2 (butadiene + ethylene → cyclohexene, with incremental ALPB toluene and PCM
  single points), TJ's Tier 1 (2,3-dimethoxybutadiene) and Tier 2 (cyclopentadiene + cyclopropene
  → endo P1a_n, with incremental ALPB dioxane). Each runs on the xtb (GFN2) and UMA recipes. TJ's
  ωB97M-V/def2-TZVPD//B3LYP/6-31G** reference values are under
  `tests/e2e/data/reference/tj-reference-b3lyp-20261123/`. The fixtures TJ promoted are in
  `tests/fixtures/v0.3.0/`.
- **v0.3.0 acceptance** (`docs/prd/v0.3.0/ACCEPTANCE_RESULT.json`, verdict `pass`, run
  2026-11-23 at `0a48204`). It ran on an NVIDIA GeForce RTX 5060 Ti, with UMA `uma-s-1p2p1`
  (fairchem 2.26.0) on CUDA and xtb 6.8.0 on the CPU. The xtb recipe passed 6 tests and the UMA
  recipe 5, with 0 skipped. Every fixture passed on both recipes and matched its promoted
  fixture, and TJ confirmed the derived SMILES. The UMA results compared with TJ's ωB97M-V
  reference, with these gated deltas:
  - n-butane gauche–anti ΔG: +0.009 kcal/mol (bound 0.5).
  - Diels–Alder ΔG_r: +0.056 kcal/mol (bound 2.0).
  - Tier 2 ΔG_r(1 M): −32.01 kcal/mol, inside TJ's −42 to −20 window.
  - Tier 1: all three gates pass on both recipes (both conformer classes kept, s-trans below
    s-cis-side, planar point within 0.1°).
- **Records**: proposed ADR-0023 to ADR-0027 (awaiting approval), and the v0.3.0 starter
  discrepancy register `docs/prd/v0.3.0/DISCREPANCIES.md` (23 rows, all closed at release).

### Changed
- **geomeTRIC is no longer a core dependency** (TJ Q3 A). It moved to the `opt-geometric` extra
  (`geometric==1.1.1`) and the dev group. The base licence profile has no exemption now. The
  BSD 3-clause Non-AI exemption moved to the new `opt-geometric` profile, which CI also gates. It
  stays in `gpu`, `mlip-mace` and `mlip-uma`, because `gpu4pyscf-cuda12x` pulls geomeTRIC in.
- **Test markers**: `e2e` is registered and deselected by default.
- **README**: v0.3.0 features. The v0.3.0 acceptance claims are derived from the record, and
  tests enforce them. The Acknowledgements section links the original
  [`Eta_Scripts`](https://github.com/tjmustard/Eta_Scripts) code and the author's Oregon State
  University dissertation (2015), where that code is also published.

### Known issues
- **GFN2 is reported, not gated, and it overbinds.** Its deltas against TJ's ωB97M-V reference
  are Diels–Alder ΔG_r −19.75 kcal/mol and n-butane gauche–anti ΔG −0.03 kcal/mol. Its Tier 2
  ΔG_r(1 M) is −52.36 kcal/mol, outside TJ's window. TJ's rule (Q-E5 "C"): "if it turns out MACE,
  UMA, or OMol25 are needed then they should become standard". The default recipe stays GFN2
  until TJ decides.
- **Cached failures (R50).** A non-deterministic engine failure stays cached as a completed
  failure row until `invalidate`, and is not retried under the same key.
- **UMA cyclohexene boats at the dedup threshold.** On UMA, HF2 cyclohexene keeps a Cs boat and a
  twist-boat 0.126 Å apart (threshold 0.125 Å), 0.31 kcal/mol apart and about 4 kcal/mol above
  the half-chair (weight ≈ 1e-3).
- **The UMA `dropped` list is not bit-reproducible.** GPU noise in the G order can swap which
  reason a dropped conformer gets (`duplicate_after_push` or `mirror_partner`) between runs. The
  kept records and counts are unchanged, and the regression does not compare the `dropped` list.
- **Per-conformer accuracy.** The accuracy check compares per-conformer quantities. Our G is
  quasi-RRHO and the reference uses pure RRHO (≤ 0.01 kcal/mol on these Δ values). The ensemble
  ΔG_r differs by `dG_r_ensemble_minus_lowest`, which is reported.
- **ADR-0023 to ADR-0027 are PROPOSED.** ADR-0024's body still names `CoordSysDict`, which is not
  importable; mission R44 corrected this, and the code builds its own coordinate-system table.
- **Carried forward from 0.2.0, still true:**
  - `import mace` sets `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` for the whole process. The fix is
    planned for when engines first share a process.
  - DFT Hessians use finite differences on the CPU, and the GPU analytic KS Hessian is used only
    for the supported classes.
  - `stability.py` pins private PySCF 2.15.1 / GPU4PySCF 1.9.2 internals.
  - fairchem engines run at `high-precision` only.
  - The GPU stability follow for fewer than three rotations is tested only with fakes.
  - The VRAM estimate does not cover GPU Hessians.
  - `PotentialResult` is frozen only shallowly (DV-23).

## [0.2.0] - 2026-11-23

### Added
- **`PotentialResult`** (`eta_rxncat.core.results`): a frozen core contract with energy (Eh),
  forces (Eh/Bohr), an optional Hessian (Eh/Bohr², `analytic` or `finite_difference`), the
  engine's identity (tag, version, content-pinned model), the device and its reason, the recovery
  steps taken and the wall time.
- **Engine interface** (`eta_rxncat.engines`): one abstract `Engine`, built from a stage with
  `from_stage`. Every result-changing option is keyed and filled into the resolved stage, so
  implicit and explicit defaults give the same cache key. Runtime arguments and the device are
  never keyed. Includes CODATA 2018 units, a finite-difference Hessian helper (step in Bohr,
  symmetrised, asymmetry recorded) and typed errors (`EngineInputError`,
  `EngineUnavailableError`, `ScfConvergenceError`, `EngineRuntimeError`). An engine that cannot
  represent a state's charge and spin refuses it and never computes something else.
- **Six engines**:
  - `rdkit_ff`: RDKit UFF and MMFF94, neutral singlets only.
  - `pyscf_gpu_cpu`: PySCF on the CPU and GPU4PySCF on CUDA from one resolved stage. It covers
    RKS/UKS/RHF/UHF, density fitting (keyed, on by default), the def2 ECP rule (`ecp="auto"`),
    ddCOSMO, C-PCM and IEF-PCM solvation (no ddCOSMO on GPU), an SCF escalation ladder and an
    internal stability analysis. On CUDA, a stage over the calibrated VRAM estimate or one that
    hits a listed out-of-memory error falls back to the CPU, with the reason recorded.
  - `xtb_subprocess`: GFN2-xTB 6.8.0 as a separate process with keyed ALPB solvation. The
    Hessian is a finite difference of xtb's gradients, because xtb's own `--hess` output is
    projected.
  - `mace`: MACE-MP-0 medium in float64, neutral singlets only, with the model file checked
    against its SHA-256 pin. `eta_rxncat` never imports `ase`.
  - `uma_direct` (`uma-s-1p2p1`) and `esen_omol25` (`esen-sm-conserving-all-omol`, TJ: "A - Ship
    it as a second model"): fairchem models on one clean-room bridge, with charge and spin passed
    through. Only the conserving OMol25 checkpoint is accepted.
- **Licence inventory** (`docs/licence-inventory.md`): external programs and weights used but
  never shipped, with licence, digest and decision. These are the xtb binary (LGPL-3.0 with
  bundled MKL/ifx, run as a subprocess; TJ F12 A), the MACE-MP-0 weights (MIT) and the UMA and
  OMol25 weights (FAIR Chemistry License v1, gated).
- **Engine test policy**: `xtb`, `mlip_mace`, `mlip_uma`, `slow` and `acceptance` markers (beside `gpu`), deselected by default, named
  acceptance environments, and `ETA_RXNCAT_ACCEPTANCE=1`, which turns every skip into a
  failure. Unit tests run offline.
- **v0.2.0 acceptance** (`docs/prd/v0.2.0/GPU_SMOKE_RESULT.json`, run at `a879590`): passed on
  an NVIDIA GeForce RTX 5060 Ti (compute capability 12.0) with PyTorch 2.13.0+cu129 and
  GPU4PySCF 1.9.2. The smoke test matched GPU and CPU to |ΔE| 1.0e-12 Eh. All six engines ran
  their acceptance cases, with the expected refusals for states an engine cannot represent. GPU
  suite: 20 passed. Plain suite: 743 passed, with the one by-design skip.
- **Records**: proposed ADR-0016 to ADR-0022 (awaiting approval), the v0.2.0 starter discrepancy
  register `docs/prd/v0.2.0/DISCREPANCIES.md`, and the calibration and support evidence under
  `docs/prd/v0.2.0/`.

### Changed
- **GPU and MLIP stack**: PyTorch 2.13.0 from the CUDA 12.9 index (`cu129`, was `cu128`) and
  `fairchem-core>=2.22`, so UMA `uma-s-1p2p1` runs natively (TJ F1 A).
- **Licence gate**: `BSL-1.0` is on the allow-list (it is in torch 2.13.0's licence expression).
  A dist-info without `Name`, or two
  dist-infos for one name, now fails instead of being skipped or resolved first-wins.
- **README**: the version badge, the Features heading and the GPU claim are derived from
  `pyproject.toml` and the acceptance record, and tests enforce them. The Roadmap is split into
  Built and Planned.

### Known issues
- **Security: `import mace` disables safe `torch.load`.** The upstream `mace` package sets
  `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1` for the whole process, so any later `torch.load` in that
  process unpickles arbitrary objects. v0.2.0 is not exposed, because the `mlip-mace` and
  `mlip-uma` extras cannot share an environment. A fix is planned for when engines first share a
  process.
- **DFT Hessians.** On the CPU they are finite differences of analytic gradients. PySCF 2.15.1's
  analytic KS Hessian is wrong at the default grid, and CPU grid response is not implemented. On
  the GPU, GPU4PySCF's analytic KS Hessian is used only for the classes the committed support
  record covers (`docs/prd/v0.2.0/evidence/pyscf-gpu-support.json`). UKS with IEF-PCM is about
  2e-4 Eh/Bohr² off and goes to finite differences.
- **SCF stability rule.** An instability counts only if λ_min < −1e-3 (keyed `stability_tol`),
  and a follow that lowers the energy by less than 1e-6 Eh (keyed `stability_noise_eh`) ends as
  stable. Shallower instabilities are no longer followed. The rule changed because threaded-CPU
  noise made PySCF's own −1e-5 verdict flaky.
- **fairchem precision.** `uma_direct` and `esen_omol25` run at `high-precision` only (keyed).
  A faster mode may be added later.
- **Private PySCF internals.** `engines/pyscf_gpu_cpu/stability.py` replays private PySCF
  2.15.1 and GPU4PySCF 1.9.2 code. A lock bump needs a re-pin, and a tripwire test fails until
  it is done.
- **From the acceptance record's `known_limits`:**
  - The GPU stability follow branch for fewer than three orbital rotations is tested only with
    fakes.
  - The VRAM estimate covers SCF and gradients only. A GPU Hessian over budget relies on the
    out-of-memory CPU fallback.
  - The plain suite in the GPU environment has one by-design skip
    (`tests/unit/cli/test_cli.py::test_console_script_smoke_skipped`).

## [0.1.0] - 2026-11-22

### Added
- **Scaffold and gates.** A `uv`-managed MIT package (`eta-rxncat`, src layout, committed
  `uv.lock`, Python 3.11–3.13) with strict `ruff`, `mypy` and `pytest` gates, CI, and the
  `v0.1.0` reference starter kept read-only under `docs/prd/v0.1.0/` with discrepancy registers.
- **Licence gates.** `tools/licence_gate.py` judges every package in a runtime environment from
  its exact licence metadata (SPDX expression, classifiers or licence field, no substring
  matching). There is one profile per install (`base`, `gpu`, `mlip-mace`, `mlip-uma`), each with
  version-pinned exemptions.
- **Core models and graph loader.** Strict Pydantic v2 contracts (`MolecularState`,
  `StageConfig`, `AtomMappingSpec`, `ThermoConfig`, `ReactionGraph` and the rest) and a YAML/JSON
  loader that rejects duplicate keys and reports every failure as one `GraphValidationError`.
- **Cache key and artifact store.** A canonical, versioned per-stage cache key and a WAL-mode
  SQLite artifact store whose completed artifacts are never silently overwritten
  (`ArtifactConflictError`; `invalidate` is the only way to replace one). Opening a store runs
  the version check, the WAL switch and schema creation within one `open_timeout_s` deadline
  (default 5 s). A file locked past it raises `StoreBusyError`, and an unknown schema version
  raises `StoreSchemaError` and leaves the file untouched.
- **Hardware probe and smoke.** `probe_hardware()` reports PyTorch/CUDA, the GPU, GPU4PySCF and a
  6.5 GiB VRAM budget, and flags broken installs. `run_smoke()` compares GPU4PySCF with PySCF, and
  a CUDA matmul with the CPU result, against numeric tolerances.
- **CLI.** `eta-rxncat validate <path>` and `eta-rxncat hardware-check [--smoke]`, with a fixed
  exit-code table and one-line errors.
- **Optional extras.** `gpu` (PyTorch from the CUDA 12.8 index, GPU4PySCF, CuPy), and
  `mlip-mace` and `mlip-uma`, which are mutually exclusive and declared as conflicting.
- **Copyleft boundary.** The core install and `src/eta_rxncat/` stay MIT/BSD or equivalent.
  Copyleft and off-list licences are allowed only as unmodified, downloaded, transitive
  dependencies of the optional engine extras (for example `ase` under `mlip-mace`), each pinned
  per profile. `tests/unit/test_package.py` fails if the package imports `ase` or any
  copyleft-exempted module, or depends on one directly.
- **GPU acceptance.** The smoke test passed on an NVIDIA GeForce RTX 5060 Ti (compute
  capability 12.0, PyTorch 2.8.0+cu128, GPU4PySCF 1.9.2) at commit `ff3991e`. The GPU SCF
  energy was −74.96302313846023 Eh against −74.96302313846122 Eh on the CPU (|ΔE| 9.95e-13 Eh,
  tolerance 1e-6), with the molecular orbitals on the device. The record is
  `docs/prd/v0.1.0/GPU_SMOKE_RESULT.json`.
- **README GPU claim tied to the record.** `tests/unit/test_identity.py` reads
  `docs/prd/v<version>/GPU_SMOKE_RESULT.json`. The README may say "GPU acceptance passed" only
  when the record's smoke status is `pass`, and then it must link the record and name its GPU.
- **README, CHANGELOG and media.** A README with logo, banner and badges. The media are a
  size-named WebP set under `media/` (`icon-<N>.webp`, `banner-<W>x<H>.webp`), and each document
  embeds the next size up from its displayed width. `tests/unit/test_media.py` checks the names
  against the pixel sizes and the embeds.
- **Author guard.** `tests/unit/test_identity.py` requires the author form
  "Thomas J. L. Mustard Ph.D." in `README.md`, `CHANGELOG.md`, `LICENSE`, `pyproject.toml` and
  the project section of `AGENTS.md`, including forms split across line breaks.
- **Records.** Proposed ADR-0011 to ADR-0015 under `lore/ADRs/`, awaiting approval (licence-gate exceptions, exact SPDX
  evaluation, the copyleft rule and the store-open order), and the plan discrepancy registers
  `docs/prd/PLAN_DISCREPANCIES.md` and `docs/prd/v0.1.0/DISCREPANCIES.md`.

### Changed
- Author name standardised to Thomas J. L. Mustard Ph.D.
