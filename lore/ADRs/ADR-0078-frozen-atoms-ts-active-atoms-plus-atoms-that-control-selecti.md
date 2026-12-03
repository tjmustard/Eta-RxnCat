## Context

TJ, answering v0.10.0 Q-O5 ("A: Core + face closure"), defined frozen atoms in his own words (verbatim):

> "Just because an atom is not part of the transition state bond forming or breaking process. If it controls the facial selectivity, it should be part of the frozen atoms in a transition state search, confirmational search, etc. So we need to define the meaning of frozen atoms to not only include the transition state active atoms, but also atoms that control selectivity or any kind of product outcome"

Until v0.9.0 the only frozen set was a TS template's `constrained_core` (ADR-0032: pre-relaxation freezes "the core"; ADR-0043: the sampler resets "the core"). Nothing said which atoms must be frozen.

## Decision

- **Frozen atoms** are a project concept, not an openconf option. For a TS template bound to a seed they are the union of: (1) the **active atoms**, every forming-bond atom and the template's `constrained_core`; (2) the **face closure**, the c, p, a and b atoms of every defined forming-bond end as `forming_bond_configuration` uses them; (3) the declared **`selectivity_atoms`** (`TSTemplateBinding.selectivity_atoms`, omitted from dumps while empty): atoms that control selectivity (facial or otherwise) or product outcome.
- The computed set is recorded per TS node with each atom's reasons (`active`, `face_closure`, `selectivity`).
- Frozen atoms are held in TS conformer sampling, ensemble pre-relaxation and run-plan graft relaxation. They are **never** applied in P-RFO, which stays an unconstrained saddle search.
- `MolecularState.active_atom_indices` keeps its gate meaning (ADR-0035/0047); it is not widened.
- The concept applies to minima when a step freezes atoms in a minimum; none does in v0.10.0.
- Amends ADR-0032 and ADR-0043: their "core" becomes the frozen atoms.

## Consequences

- `sampler: etkdg` gives v0.9.0's sampler, but not v0.9.0's results where the frozen set grew.
- `selectivity_atoms` are only ever declared from a source; eta never invents them.

Proposed by resolve at the v0.10.0 compile; this is TJ's definitional decision, and he approves it with `/hyper-lore-approve`.
