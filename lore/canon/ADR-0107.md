## Context

ADR-0042 (CANON) judges a TS's face at each forming-bond end from the end's two lowest-index neighbours in the
seed's perceived graph, other than its forming partner.

At the GFN2 saddle of the S_N2 case (v0.10.5), both C–Cl are 2.211 Å, under the 2.23 Å bond cutoff. The leaving Cl is
perceived as bonded to the carbon and becomes one of the two neighbours. It is in a line with the carbon and the
incoming Cl, so the volume is 0, and a correct saddle is refused `seed:face_undetermined`. On UMA the same bond is
2.320 Å, outside the cutoff, and the face reads −1.

TJ, 12-10 ("G: A"): the fix is a committed v0.10.6 item, and the GFN2 barrier is run again with it.

## Decision (amends ADR-0042)

1. **A declared breaking partner is not a face reference when at least two other neighbours remain.** The two
   reference atoms are then the two lowest-index neighbours left after removing the forming partner, any other
   forming-bond partner, and every atom joined to the end by a bond in the template's `breaking_bonds`.
2. **Otherwise the breaking partner stays,** as under ADR-0042.
3. **The choice reads the graph and the declared pairs, never the geometry.** A seed and its members are judged on the
   same graph, so they always use the same reference atoms.
4. **The frozen atoms follow the same rule,** because they include the atoms the face reads.
5. A template with no `breaking_bonds` is judged exactly as before.

The sign convention, the degenerate-volume limit and the exclusion reasons of ADR-0042 do not change.

## Consequences

- On the committed saddles: GFN2, refused → −1; UMA, −1 → −1.
- No shipped plan's face, frozen atoms, `plan_sha256` or stage key moves. Only the two S_N2 plans and the CPA ensemble
  plan declare breaking bonds.
- A user's plan that sets both `expected_face` and breaking bonds may now read other reference atoms. Its sign can
  flip, and the TS is then refused `face_mismatch_pathway` until the plan is corrected. No shipped plan sets both.
- A breaking partner that was frozen only as a face reference is no longer frozen. A plan that needs it held lists it
  in the constrained core, as every shipped plan does.

**Known limit 1: a planar centre.** Two remaining neighbours are not always enough. If they lie in a plane with the
centre and the forming partner, the volume is 0 and the face is refused, where ADR-0042 alone would read a sign from
the breaking partner. Close to that plane the sign is noise, which can exclude a good member as `face_mismatch`. The
risk is a false refusal; the red team found no route to accepting a wrong face. A fallback on the volume was rejected:
near the limit, a seed and its member would use different reference atoms.

**Known limit 2: the orientation check.** A declared orientation centre still reads its three lowest-index neighbours,
the breaking partner included. A centre whose leaving atom sits inside the cutoff can be refused
`seed:orientation_ambiguous`. This rule does not carry over: without the partner, a plain S_N2 carbon is nearly flat at
its saddle.

Both limits matter when a case brings a planar reacting centre or a chiral S_N2. Neither affects a shipped case.

## Status

PROPOSED by resolve at the v0.10.6 compile (2026-12-12). Slice 01 of mission OPR.0.10.6 builds it. Amends ADR-0042
(red team M-2, M-3).
