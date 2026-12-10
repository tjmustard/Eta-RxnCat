## Context

ADR-0098 (CANON) moved every dedup onto one exact, graph-consistent pairing (`EnsemblePairing`). It left the
mirror/degeneracy check on the old SMILES automorphism table (decision 6, with the 100,000 cap).

TJ, Q-D3 (12-04): "B: move it too".

Resolve's PM-D2 (12-10, worktree `ee61631`) replayed the old and the new check on every stored SMILES-species minima
ensemble it could find: 162 of 181 entries (13 without a store, 6 `perceived_graph`).
- The old check reproduced every stored decision.
- The new check, with the ensemble guard's singletons in the g build, changed 22 g decisions (6 distinct, Tier t2
  P1a_n and t4 downstream_exo_minor). Every one was caused by guard singletons, and none changed without them.
- 0 of 110 partner decisions changed, and no `PairingError` was raised.

TJ marked the S_N2 page 4A (12-10 ~03:50Z): the g check drops all guard singletons.

The red team (M-4) found that `PairingError` is raised in eight places and caught nowhere, at six sites.

## Decision

1. **g on the pairing.** `conformer_chiral` pairs a conformer with its own x-inverted image through a pairing built
   over the two **without guard singletons**.
   - A structure and its mirror image have identical interatomic distances, so perception cannot differ, and a
     singleton can only block a true automorphism.
   - The pairing uses: proper rotations only, every atom, the 0.125 Å RMSD with `le`, D = 0.781 Å, and the
     free-rotor rule.
   - `graph_achiral` (SMILES tags) still decides whether g can be 2.
2. **Partners on the pairing, with the guard.** `drop_mirror_partners` builds one pairing per species over every
   record and every record's image, with the ensemble guard (ADR-0098 decision 5).
   - It visits records by (G, index).
   - A record is dropped if a kept one pairs with its image.
3. **`PairingError` is caught once, in `EnsemblePairing`.** A refused pair is not the same, so both structures are
   kept (the fail-safe direction).
   - A refused build compares nothing.
   - `pairs_refused` is recorded and omitted at 0.
   - On the mirror path, a refusal gives g = 1, keeps partners and records `mirror_pairing_refused`.
4. **The run record names the mirror method.**
5. **Known limits:** `perceived_graph` species keep g = 1 with no mirror enumeration. The 19 entries PM-D2 could not
   replay are a stated coverage gap.

## Consequences

- The automorphism table and its cap leave the mirror path. They remain only in thermo (ADR-0098 decision 6, amended
  here).
- On the replayed records nothing changes. A future change would move ΔG by at most RT ln 2 = 0.41 kcal/mol.
- One bad geometry no longer crashes a plan at any dedup site.

## Status

PROPOSED by resolve at the v0.10.5 compile (2026-12-10). Slice OPR.0.10.5.4 builds it. Relates to ADR-0098 (amends
decision 6's list of remaining tables), ADR-0044 and ADR-0096.
