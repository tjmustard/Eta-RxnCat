## Context

TJ, 12-05 ~21:15Z: "Many of the failed TSs were do to a hydrogen transfer. This is not part of the reaction. Some minima were also hydrogen transfers. We need to ensure the chemical structure between the SI structures and the output structures are the same." Q-S1 (~21:20Z): minima as well as TSs. Q-S2 (~21:20Z): "i: record, don't gate (Rec)" for metal–heavy contacts.

What eta does today (`b438fcd`):
- ADR-0035 and ADR-0047 (CANON) report TS connectivity and never gate it.
- The topology audit (ADR-0074) gates minima per member, but a metal minimum is always record-only (v0.10.0 M-3). That is how the Ru GFN2 int4atrans N75–H79 → Ru0 transfer was kept.
- The TS seed is compared with its SI geometry only on the fallback path, and samples are compared with the seed's own end point.

`same_chemistry` (ADR-0085) already detects every transfer TJ named. On the shipped outputs:
- the draft's offline re-check found 26 of 30 promoted structures exact;
- all 4 failures are NHC TS5RR's H86 O69→N85 under UMA, which TJ ruled acceptable (Q-S3, ~21:25Z).

## Decision (amends ADR-0035 and ADR-0047; amends the PROPOSED ADR-0074 and ADR-0085; sibling of ADR-0094)

1. **One rule, `identity_check`, at every comparison.** It covers:
   - minimum members at every optimisation level;
   - the TS seed on the main path;
   - TS samples and CREST starts;
   - re-optimising refine levels.

   The reference is always the **SI structure's graph**, never the seed's own end point.
2. **Exempt pairs.** Declared forming and breaking pairs are removed from both graphs. An H in a declared X–H pair must still lie within the bound of at least one declared partner, else `h_not_single_parent`. For a forming partner the bound is the forming-distance maximum the TS validator already applies to that TS (the template's `forming_window_angstrom` max when set, else the validator's window via `forming_window_for`); for any other declared partner it is the perceiver cutoff. (Amended by lead ruling 1, 12-06: the perceiver cutoff alone fails every forming H at a TS, e.g. the shipped Cu TS's H79–C81 at 1.667 Å vs the 1.52 Å C–H cutoff.)
3. **Metal–heavy contacts are recorded, never gated** (TJ Q-S2), with both distances. **Metal–H pairs are never exempt**: an H that moves onto a metal fails.
4. **X–H changes always fail**, whatever `topology_policy` says: `identity_changed:h_count_differs`, `h_not_single_parent` or `protected_h_moved`. `exact` and `h_relabel` pass.
5. **A TS's non-metal heavy bonds are gated against the SI graph** (`identity_changed:heavy_bonds_differ`). This is wider than TJ's X–H words, and it is stated here so that it is approved knowingly.
   - Evidence: 0 heavy differences on every shipped seed, on 850 Ru CREST starts and on 8 sampled Ru UMA members (resolve, 12-06).
   - A minimum under `topology_policy: report` records a non-metal heavy change, as today.
6. **Allowed H moves (TJ Q-I1 A).** A TS template in a **new** plan file may declare `allowed_h_moves: [[H, X, Y]]`:
   - X and Y are N, O or S, and all three are declared active atoms;
   - H on X or on Y is one state, and the record names where it ended.

   NHC declares `[86, 69, 85]` on TS5RR and TS5SS. It is never declared in case.yaml.
7. **`breaking_bonds` (TJ Q-I7 A).** One field on the TS template, keyed in the `ts_opt` stage when non-empty. v0.10.4 reads it only for the exemption in item 2. Its later use is ADR-0094 item 4's, whose CANON wording reads: "P-RFO's first-step mode pick and the overlap use the signed reaction vector (forming pairs contract, breaking pairs extend), for a TS that also sets its per-TS share and threshold".
8. **ADR-0094's stop rule on sampled members (TJ Q-I3 B, with the follow-up "A: keep B, measure first (Rec)").** ADR-0094 item 2's two-sided rule applies to every **searched** member at a gated level of a TS that sets a per-TS threshold (Ru TS_cis and TS_trans at 0.35). It does not apply to TSs at the global 0.50 (CPA, NHC). It is checked after the run from the records ADR-0094 item 5 writes; a break withholds the rows and is stop-and-report.
   - Measured before compile on 8 sampled Ru members: no break. Reaction overlap minimum 0.421 (TS_trans; the shipped seed is 0.420); non-reaction maximum 0.289.
9. A failed search records its last frame's identity (never gated). Every record field is omitted at its default, so committed records re-dump byte-equal. Old codes (`connectivity_changed`, `bond_changed:*`) stay valid.

## Consequences

- The NHC shipped `uma.plan.yaml` fails TS5RR under this rule, so NHC's tutorial plan becomes `uma.gate.plan.yaml` (the shipped plan plus item 6's declaration). The shipped plan stays in the case as `superseded`.
- The Ru GFN2 int4atrans member is excluded (`identity_changed:h_count_differs`). No gated row changes.
- The v0.10.4 push waits on TJ's approval of this node.
