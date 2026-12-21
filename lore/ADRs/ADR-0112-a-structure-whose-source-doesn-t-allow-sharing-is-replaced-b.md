**Context.** Until v0.10.6 the repository held structures from Liu 2013, Cheong 2004 and Falcone 2021, and results calculated from them. The first two papers' supporting files are CC BY-NC 4.0. The third's states no licence. TJ decided on 2026-12-14: "A: Yes, build as planned (Rec)", "A: Keep numbers, drop geometry (Rec)", "B: Move out of git (rule)".

**Decision.**
1. **Two ways out.** A case that reproduces a paper reads the paper's structures from the user's copy (ADR-0099). A test that only needs a structure of that kind uses one that eta builds.
2. **What "eta builds" means.** The inputs are a SMILES, a DOI, atom numbers, a list of bonds, and a table of round distances and torsions, all committed before the first search. Apart from what the next paragraph names, no file, distance or angle from the paper, and no earlier result that began there, is an input, a fallback or an alignment target. A chain of sha256s links start, settings and result.
   **What did come from the old files:** the elements, the bonds, the atom order and which atom holds the acid proton, read from the 23 old files by a script that prints no coordinate and no distance. The order is kept so that existing index lists stay valid. The orientations (endo, exo, anti, syn, the rotamers and their angles) are our choice, from the words. The architect seat (an agent) chose them. It had already read a few of the paper's distances in this repository (`e2e9/SOURCES.md`) and used none; the 1.6 Å set for the acid hydrogen bond is a usual value that happens to fall in the same range.
3. **What it doesn't mean.** The result isn't numerically different from an earlier eta result at the same saddle and level. Only its origin differs. TJ was told this before choosing.
4. **When a TS counts.** One imaginary mode along the forming bonds by the limits in force, the bonds of the SMILES, and the face or orientation rule written down for that TS before its search. If several members count, the one with the lowest free energy is the structure. An earlier energy is reported and decides nothing.
5. **Papers' numbers stay.** Printed energies, barriers and selectivities are cited facts.

**What this changes elsewhere.**
- **ADR-0027** says how candidates are committed and who may read them. It doesn't say that they must be kept. The candidates of v0.3.0 to v0.10.0 and CPA's were removed once, unopened. The rule holds for later releases.
- **ADR-0040** wants the paper's geometry to pass the mode check and sets the windows there. The windows of these twelve TSs stay. Their basis is the old measurement, which is a remaining link to the papers. A new window for a structure of our own is measured at our saddle.
- **ADR-0099** covers CPA unchanged. Its rule that a geometry optimised from a restricted file is restricted too is why the old results lose their geometry.

**Consequences.** GitHub's tests no longer start from the published geometry. Old acceptance tests compare numbers and recompute less.
