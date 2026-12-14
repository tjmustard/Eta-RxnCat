## Context

ADR-0094 (CANON) item 2 puts a per-TS overlap threshold at least 0.05 below every measured reaction-mode overlap and at
least 0.03 above every measured non-reaction real-mode overlap, "over every measured geometry of that TS".

The second limit separates the reaction mode from the others. It assumes that the geometry has a reaction mode. L1_R,
one of the four Ir TSs of v0.10.6 (Faiges 2021), has none on UMA at the paper's geometry: no imaginary mode at all. An
ordinary mode there, at 1517 cm⁻¹, has a signed overlap of **0.538**. Read literally, item 2 then needs a threshold of at
least 0.568 and a reaction mode of at least 0.618. The three Ir saddles found on UMA have 0.510 to 0.555, so L1_R could
not ship even if a correct saddle were found.

TJ, 12-13, Q-L5: "A: one-imag only (Rec)". He was shown the 0.538. **This was decided before L1_R's second attempt ran.**

## Decision (amends ADR-0094 item 2)

1. **The "at least 0.03 above" limit counts only geometries of that TS that have exactly one imaginary mode,** by eta's
   own count (`n_imaginary`).
2. **A geometry left out this way is still reported.** That TS's record gives its highest non-reaction overlap, the
   mode's frequency, the number of imaginary modes, and that it is not counted for this reason. For L1_R that is 0.538 at
   1517 cm⁻¹, with no imaginary mode, at the paper's geometry on UMA.
3. Nothing else in ADR-0094 changes. The "at least 0.05 below" limit, the stop rule and TJ's approval of each value stay.

## Consequences

**The cost.** The paper's geometry no longer limits the threshold of a TS like L1_R. A wrong mode that looks like the
reaction there would show only in the record, and nothing would stop on it.

**No threshold already set or approved changes.** The amendment only removes geometries from one limit, so it cannot make
a valid threshold invalid. Checked on the stored Hessians and records (resolve, 12-13):

| TS | Threshold | Geometries left out | Lower limit, before → after |
|---|---|---|---|
| Ru TS_trans, TS_cis | 0.35 | none: one imaginary mode at each geometry behind the value | 0.343 → 0.343 |
| S_N2 | 0.85 | none: one imaginary mode at both saddles | unchanged |
| Ir L2_S | 0.45 | none | 0.423 → 0.423 |
| Ir L2_R | 0.45 | none | 0.436 → 0.436 |
| Ir L1_S | 0.45 | the paper's geometry: two imaginary modes (−444 and −145 cm⁻¹), highest real-mode overlap 0.399 | 0.429 → 0.415 |

- **L1_S is also affected, but its 0.45 is not:** it is valid with or without that geometry. Its 0.399 at 2063 cm⁻¹ goes
  in its record under item 2.
- CPA and NHC use the global 0.50, so item 2 does not apply to them.
- The v0.10.4 Ru ensemble members that broke item 2 did not set the 0.35. TJ's ruling on them (12-08, "B: report with a
  note") stands and is not reopened here.

If L1_R's second attempt finds a saddle, its threshold comes from that saddle and from any other measured geometry with
exactly one imaginary mode, and goes to TJ for approval.

## Status

PROPOSED by resolve for mission OPR.0.10.6 (2026-12-13). Amends ADR-0094 item 2. The push waits for TJ's approval.
