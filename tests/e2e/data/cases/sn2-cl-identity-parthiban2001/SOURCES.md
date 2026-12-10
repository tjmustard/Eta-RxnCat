# Sources: the charged S_N2 benchmark (sn2-cl-identity-parthiban2001)

The gas-phase identity S_N2 reaction Cl⁻ + CH₃Cl → ClCH₃ + Cl⁻ at charge −1, multiplicity 1: the
ion–dipole complex Cl⁻···CH₃Cl (`cpx`) and the D₃ₕ transition state (`ts`), each CH₃Cl₂⁻, 6 atoms. It
is a benchmark end-to-end case for charged closed-shell support (v0.10.5, TJ Q-X1 A, 12-04), not a
catalyst-family case: `case.yaml` is schema 2 with `family: benchmark`
(`docs/case-studies/POLICY.md`).

## Source and licence

Parthiban, S.; de Oliveira, G.; Martin, J. M. L. Benchmark ab Initio Energy Profiles for the
Gas-Phase SN2 Reactions Y⁻ + CH₃X → CH₃Y + X⁻ (X,Y = F,Cl,Br). Validation of Hybrid DFT Methods.
*J. Phys. Chem. A* **2001**, *105*, 895–904, DOI
[`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000).

- © 2001 American Chemical Society. Crossref lists no licence (checked 2026-12-10, `api.crossref.org`
  works record for the DOI: title, authors, volume 105, pages 895–904 match).
- Committed from the paper: one printed number, the central barrier 13.61 kcal/mol, with the one
  printed line holding it (`case.yaml` L1). No coordinate, prose, table, figure or file of the paper
  is committed (TJ Q-J6 A: printed numbers only).

Free energies (every node's G in the run's summary) are quasi-RRHO: Grimme, S. Supramolecular binding
thermodynamics by dispersion-corrected density functional theory. *Chem. Eur. J.* **2012**, *18*,
9955–9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). No ΔG is
compared with the paper.

## Where each item is printed

| Item | Where |
|---|---|
| L1, the central barrier ΔH‡_cent = 13.61 kcal/mol, Cl row, W1′ (the W2h row prints 13.61 too) | article Table 4, p. 900 |
| the computed values are "bottom-of-the-well" (zero-point exclusive) | article p. 901 |

**Why ΔE.** Table 4 labels its columns ΔH, but the article states that all its values are
bottom-of-the-well, zero-point exclusive, and compares the central barrier with experiment (13.66
kcal/mol) on that basis. So eta compares the electronic barrier ΔE‡ (`energy: e`, ADR-0093), never G
or H.

**Transcription.** L1's quote is the printed row `Cl W1′ 10.54 3.07 13.61` (complexation energy,
overall barrier, central barrier). `sha256_a` is of the row as `pdftotext -raw` prints it; `sha256_b`
of the row as `pdftotext -layout` prints it, whitespace collapsed and cut at the row's fourth cell
(the layout line carries the neighbouring column's prose). Both are of the NFC UTF-8 bytes and are
equal. The source is TJ's copy of the article, outside the repository.

## The structures: built by `seeds.py`

No coordinate comes from the paper. `seeds.py` (in this directory) writes `xyz/cpx.xyz`,
`xyz/ts.xyz` and `graph/sn2.graph.yaml`; `seeds.py --check` writes nothing and exits 1 when a
committed file differs. It is the construction resolve's PM-C1 used (`pmc1.py` `seed_cpx`,
`seed_ts`; the coordinates are byte-equal to PM-C1's seed files).

| File | sha256 |
|---|---|
| `seeds.py` | `82766ce736fae8a5c483ccad6e4577b9a90676b7e5c0b21e8d0cf2e60758a0ec` |
| `xyz/cpx.xyz` | `e7a87f5ca1240727a0e7b791af5c022c616bdab7c26de4e918a4cbc38d35b30b` |
| `xyz/ts.xyz` | `ff373a90fa20e9c82576aec41ae3157fdddbf8c017949fa69d69f12c19752ec3` |

- **Atom order.** `AddHs(ClC.[Cl-])` order, 0-based: Cl0, C1, Cl2 (the nucleophile), H3, H4, H5.
  `seeds.py` checks it against RDKit before it writes.
- **`cpx`**, C₃ᵥ: C1 at the origin, Cl0 at +z 1.8 Å, Cl2 at −z 3.2 Å (collinear), C–H 1.09 Å,
  ∠H–C–Cl0 108.5°, the three H on the Cl2 side.
- **`ts`**, D₃ₕ: both C–Cl 2.3 Å, planar CH₃, C–H 1.08 Å.

## Index order and the TS

- The `ts` binding forms C1–Cl2 (`forming_bonds [[1, 2]]`) and breaks Cl0–C1 (`breaking_bonds [[0,
  1]]`); the core is Cl0, C1, Cl2. `case.yaml` lists the same pairs, so `case check`'s
  `plan_bonds_differ` holds for both plans.
- Both plans opt the TS into G-E (ADR-0103, PROPOSED) at TJ's marked values (S_N2 page 1A, 12-10):
  signed overlap 0.85, per-bond score 0.70, noise band 0.02. The values were set from the same
  saddle, so they are a regression guard; the energy window is the independent test.
- The TS's C–Cl distances (about 2.2–2.3 Å) sit near eta's C–Cl bond cutoff and may perceive either
  way; the identity gate sets both declared pairs aside (ADR-0095).

## The gate

- `K1` (sign) and `K2` (window [10.61, 16.61] kcal/mol, margin 1.0): the UMA ΔE‡ from `cpx` to `ts`
  against 13.61, i.e. the sign and |ΔE‡ − 13.61| ≤ 3.0 (TJ Q-K3 A, 12-10). L1 is confirmed by that
  answer (`confirmation_ref: Q-K3`).
- Basis: `measurements/PMC1.json`, resolve's PM-C1 run through eta's own engines, optimizer and
  P-RFO at eta `ee61631`: UMA 14.202 kcal/mol (+0.59 from 13.61). A miss of the window is
  stop-and-report, never re-tuned.
- `K1g`: the GFN2 ΔE‡, reported only (PM-C1: 10.60).

## Not in this case

- No separated reactants (TJ's S_N2 page 3A, 12-10): PM-C1 found that geomeTRIC cannot optimise a
  lone `[Cl-]`. So the complexation energy and the overall barrier are not compared.
