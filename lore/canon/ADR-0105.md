## Context

ADR-0098 decision 8 (CANON, TJ b′ 12-08) lets the H of a free CH₃, NH₃ or SiH₃ leave the comparison, because a
methyl at another angle is the same conformer. A contact test (covalent-radius sum + 0.45 Å) keeps an agostic or
bridging H compared. CF₃ was out of scope.

TJ, Q-K5 (12-10 ~04:20–04:40Z): "B: yes", against the recommendation. The rule extends to CX₃, with the same kind of
contact test. A CX₃ in contact keeps its X compared.

The advisor told TJ the risk, and TJ accepted it:
- merging 60° CF₃ rotamers can hide a distinct, lower conformer;
- F makes real contacts: an H-bond acceptor, or an ion pair as in CPA.

## Decision

1. **Candidate:** a carbon with exactly four neighbours in the reference graph: three X of one element (X ∈ {F,
   Cl}), each bonded only to that carbon, and one other non-H atom.
   - Mixed CX₂Y, CX₂H and CX₄ are not candidates.
   - CH₃, NH₃ and SiH₃ keep decision 8 unchanged.
2. **The strict contact test.** The candidate is refused when, in any structure of the ensemble (the reference and
   every member), some X has an atom closer than the sum of the two atoms' van der Waals radii, and that atom is
   not within three bonds of the X.
   - The radii are RDKit's `GetRvdw` (Bondi-type values; Bondi, *J. Phys. Chem.* 1964, 68, 441–451, doi
     10.1021/j100785a001).
   - This is stricter than the CH₃ test, by design.
   - The refusal is recorded with reason `vdw_contact`.
3. **Fail-safe:** a candidate with its centre or any X in the guard's uncertain set is refused, as for decision 8.
4. **The replay:** every stored dedup block is replayed through the rule. Every merge it changes goes to TJ on the
   Phase 3 page before the release.

## Consequences

- An isolated CF₃ or CCl₃ no longer splits an ensemble into rotamers that differ only by its turn.
- A CX₃ whose X touches anything beyond three bonds stays compared, so a contact-held rotamer survives.
- **The residual risk is the one TJ accepted:** a distinct, lower rotamer whose distinguishing contact lies outside
  every structure's vdW sums would be merged.
- No shipped case's SMILES carries a CX₃ at `ee61631`, so the rule is proven by unit tests and the replay until a
  case has one.
- **Limit (measured 2026-12-10, slice 05; TJ chose to approve with this note, 2026-12-10).** With the three-bond
  exclusion, on a chain of two or more carbons beyond the CX₃ carbon, an H on the second chain carbon is four bonds
  from an X. It sits inside the X···H vdW sum even when staggered (MMFF all-anti: F···H 2.60–2.63 Å against 2.70 Å;
  Cl···H 2.85–2.88 Å against 3.00 Å). So the rule merges only tops with nothing beyond three bonds of an X (CX₃–CH₃,
  CX₃–CN and the like). A CX₃ on a chain stays refused (`vdw_contact`), and its rotamers are kept apart. This is
  conservative: it merges no distinct structures. Revisit on the first real CF₃-on-chain case.

## Status

PROPOSED by resolve at the v0.10.5 compile (2026-12-10). Slice OPR.0.10.5.5 builds it. Amends ADR-0098 decision 8.
