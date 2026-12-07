## Context

eta's CREST TS sampler (ADR-0087, PROPOSED) passes no `-ewin`, so CREST 3.0.2 keeps its default 6.0 kcal/mol window at GFN-FF. eta then searches the first 10 distinct starts at UMA, and the 3.0 kcal/mol Boltzmann window (ADR-0044) applies only after optimisation. ADR-0087 says CREST's energies are "never reported, windowed, weighted or thermo-used".

TJ (12-06 ~02:45Z): the pre-optimisation filter "is usually greater than 3 kcal/mol. The amount over 3 kcal/mol depends on the level of theory compared to the TS optimization level of theory and the ability of the conf search to find all conformers." Later (~02:50Z): "I would recommend a conservative window by increasing it by 1-2 kcal/mol above what is found. But it would be great if we can determine the window size by chemistry and level of theory difference. This would be something we do over time."

Measured by resolve (12-06), on 7 Ru start→saddle pairs, GFN-FF (constrained relaxation) vs UMA G:
- the largest re-ranking is **6.72 kcal/mol**;
- the TS_cis seed sits 2.06 kcal/mol above the GFN-FF minimum, yet it is the UMA minimum.

So CREST's 6.0 window is narrower than the measured gap.

## Decision (amends ADR-0087's "never reported"; ADR-0044's window is unchanged)

1. **TJ Q-I8 A: "A: 8.7 kcal/mol (Rec)".** The pre-optimisation window is 8.7 kcal/mol, the largest measured re-ranking 6.72 + 2, applied as CREST's `-ewin` through a keyed option (`crest_energy_window_kcal_mol`; `crest.impl` 2).
   - CPA and NHC use it until their own gap is measured.
   - A case whose measured gap exceeds 6.72 changes only on TJ's word.
   - The 3.0 kcal/mol Boltzmann window stays.
2. **CREST's energies are recorded** as sampling-level provenance, relative to the block's lowest, and **shown** with the window's basis, margin and value per case. They stay never weighted, never windowed by eta and never thermo-used.
   - The coverage and window records are written on the **sampled (gated) level**, where CREST and the member searches run.
   - A refine level (a single point or re-optimisation of the kept members, e.g. Ru's `gfn2_alpb_toluene`) inherits those members and carries no coverage or window record of its own. `refine._sampler_record` keeps only the sampler provenance fields.
   - Wording amended 12-07 to match the v0.10.4 build.
3. Each member's re-ranking (sampling level → gated G, seed-relative) is measured and shown per case.
4. Deriving the window per chemistry and level gap, and revisiting it after research, are roadmap items. 8.7 stands until TJ says otherwise.

## Consequences

- CREST keeps more conformers, which costs more pre-dedup time (the memory is bounded by the chunked RMSD).
- The v0.10.4 push waits on TJ's approval of this node.
