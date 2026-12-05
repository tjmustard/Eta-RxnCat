---
slice: OPR.0.10.2.2
candidate_sha: 498d97d27299968fc279f38347f5f724dbe23730
artifact_type: guard
verdict: CLEAR
money_evidence: "fix iteration 2: K4 relabelled as a ddG-dagger with UMA qRRHO
  (Grimme 2012) in the Phase 3 body; no run, no number changed"
---

# Slice 02 builder addendum, iteration 2 (not a QA verdict)

One label in the Phase 3 body (`<home>/.cache/eta-rxncat-tmp/exec0102-02r/phase3-v0102-body.md`). No run;
candidates, acceptance record and every number unchanged.

- Audit finding: row K4 (and the note on the `gfn2_alpb_toluene` TS rows) called a free energy an
  electronic energy. K4 is a ΔΔG‡: GFN2-xTB ALPB(toluene) single-point energy plus UMA's quasi-RRHO
  free-energy correction (Grimme, Chem. Eur. J. 2012, 18, 9955, DOI 10.1002/chem.201200497), on the
  UMA structures. Both places now say so and cite Grimme 2012.
- Searched the body for "ΔΔE", "ΔE" and "single point": the remaining ΔE mentions (the pre-build
  UMA ΔΔE‡ at the SI geometries and the SI-derived ΔE‡, ΔΔE‡) are electronic energies.
- Body sha256: `0d0f0550...5fdc` (judged) -> `3cc1ce6a...90af`. Iteration 1's body is kept beside it
  as `phase3-v0102-body.iter1.md`.
- Not changed: the same wording in `docs/tutorials/nhc-michael-wang2020.md` ("single-point ΔΔE",
  row K4) is outside this slice's touches; the lead carries it to slice 03.
