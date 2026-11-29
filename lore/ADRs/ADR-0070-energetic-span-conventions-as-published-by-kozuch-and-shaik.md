## Context

The v0.8.0 starter's sum-over-states TOF had an inverted numerator and a clamp (DV-04, DV-05). TJ
chose Q-B2 A: transcribe worked examples from a cited paper, preferably Kozuch & Shaik, and confirm
them at Phase 3; he supplied the primary PDFs (Q-PM6 A). Resolve read them: Kozuch & Shaik, Acc.
Chem. Res. 2011, 44, 101 (10.1021/ar1000956); Uhe, Kozuch & Shaik, J. Comput. Chem. 2011, 32, 978
(10.1002/jcc.21669); Kozuch & Martin, ChemPhysChem 2011, 12, 1413 (10.1002/cphc.201100137).

## Decision

- **Conventions as published.** ΔG_r < 0 is exergonic. δG′ = ΔG_r for each (TS, intermediate) pair
  where the TS follows the intermediate in the forward cycle, else 0, assigned by cycle position
  (Acc. Chem. Res. and J. Comput. Chem. print the index test with numberings one step apart). δE =
  T_TDTS − I_TDI, plus ΔG_r when the TDTS precedes the TDI. X_TOF as published; the TS and the
  intermediate degrees each sum to 1.
- **Numerics.** Log-space sum-over-states with `expm1`; no clamp; non-finite refuses.
- **Mass balance** is checked, never inferred (v0.4.0 Q5 A); a state's G is its node's G plus its
  free species' G (counts included), each with its own standard-state correction once; an
  intermediate's G is its species ensemble G, a TS's is its pathway G.
- **Off-cycle sinks** are reported, not modelled.
- **Tolerances** come from the printed precision of each source value, computed in the test.

## Consequences

- A cycle written in either paper's numbering, or rotated, gives the same result.
- TJ confirms the transcriptions (and two assumed temperatures) at Phase 3.
- Branched, concentration-dependent and multi-cycle spans are out of scope.
