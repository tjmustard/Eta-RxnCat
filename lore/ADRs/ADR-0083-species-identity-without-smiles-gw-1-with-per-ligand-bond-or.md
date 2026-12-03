## Context

TJ v0.10.0 Q-O3 "B: Pull metal work in" moves v0.10.3's graph-identity species (GW-1) into v0.10.0; GW-2 (metal bond perception) stays in v0.10.4 (TJ Q-U1 A, 12-01). RDKit `DetermineBonds` has no d-block valences, so a metal minimum cannot be bound from a SMILES. The red team (rev 1 C-1) measured that a single-bond, connectivity-only molecule handed to openconf puckers aryl rings (worst 0.448 Å out of plane on the Cu TS), while per-ligand bond orders perceived with the metal removed keep them planar (0.026 Å).

## Decision

- `SpeciesBinding.identity: "smiles" | "perceived_graph"` (default `smiles`, omitted from dumps). A `perceived_graph` species is identified by `graph:<sha256-12>` of today's `perceive_bonds` graph (unchanged), needs at least one seed, checks seeds by graph isomorphism (`seed_graph_mismatch`), takes σ from bonds and g = 1.
- A metal under `identity: smiles` is refused (`metal_requires_perceived_graph`); `sampler: etkdg` on a perceived graph is refused (`etkdg_needs_smiles`).
- openconf searches it from its first seed with a molecule whose ligand bond orders come from `DetermineBonds` per ligand with the metal removed (charge 0, then +1, then −1, accepted only if connectivity matches); metal–ligand bonds are single. Connectivity and `perceive_bonds` never change. An undeterminable ligand fails clearly (`openconf_ligand_bond_orders_failed`).
- The topology audit is record-only for metal species; dedup uses H-suppressed automorphisms and heavy-atom RMSD, recorded; σ at the automorphism cap is 1, recorded `provisional`, and propagates to every ΔG row that uses it.

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
