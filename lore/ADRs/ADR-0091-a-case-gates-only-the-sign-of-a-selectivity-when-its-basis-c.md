**Context.** eta v0.10.2's NHC case (Wang et al., J. Org. Chem. 2020) has a measured UMA basis for
ΔΔG‡(SS − RR) of [+0.487 at the SI geometries, +3.548 after a UMA P-RFO]. The first value lies within
1 kcal/mol of zero, so no window can clear ADR-0040's 1 kcal/mol margin. The relaxed value's sign also
depends on a proton (H86) moving from O69 to N85 in TS5RR during the UMA search, which a seeds-only TS
member records nowhere in the released product.

**Decision.** When a case's measured basis cannot clear the 1 kcal/mol window margin but every basis value
has the literature anchor's sign, the comparison gates the **sign** only (POLICY.md allows it; Q-E3 A,
Q-E5 A). A sign gate is read together with each gated TS's start → end bond record (the case TS-review
helper): a fail, or a TS whose recorded bond change contradicts the basis, is stop-and-report, never a
re-run for a better outcome.

**Consequences.** The NHC K1 row passes or fails on sign alone, and its name states what it measures: "UMA
gas-phase ordering of the relaxed TS pair (H86 on N85 in both)". The release never claims that UMA
reproduces the paper's sign. ADR-0089's title ("measured-window") omits the sign gate; the lead carries that
wording note to TJ.
