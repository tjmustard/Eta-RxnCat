## Context

ADR-0106 (CANON) puts a principal-moment pre-filter in front of the exact pairing of ADR-0098. To be safe for every
structure it needs a worst-case floor, about 1,042 W. That floor is so high that the filter skips **0 pairs** on every
shipped case. TJ, 12-11: "B: approve + revisit item (Rec)". The revisit was to drop the filter or tighten it, and a
tighter one had to stay a proof.

A tighter filter exists. It tests the quantity the merge rule uses, the RMSD, and needs no masses, no measured
tolerance and no floor.

**The bound.** Take the pairing's own N atoms (free-rotor atoms left out) of structures a and b, each centred on the
mean of those atoms. Let σ_k be the singular values of each N × 3 coordinate matrix, in descending order. For every atom
mapping and every rotation:

> RMSD ≥ √( Σ_k (σ_k^a − σ_k^b)² / N )

- *Why:* the right-hand side does not change when atoms are renumbered or the structure is turned, because both multiply
  the matrix by an orthogonal one. Mirsky's inequality bounds the distance between any two matrices by the distance
  between their singular values: Mirsky, L. *Q. J. Math.* **1960**, *11*, 50–59, DOI 10.1093/qmath/11.1.50.
- The pairing merges two structures only when their RMSD is inside the site's limit. A bound over the limit therefore
  rules out every mapping the pairing could try.

**Measured (12-12, the v0.10.4 stores, at `18a65a4`).** Every pair was also paired in full.

| Case | Sampler pairs | Would skip | Wrong skips |
|---|---|---|---|
| CPA | 17,767 | 57.8 % | 0 |
| Ru | 21,515 | 52.9 % | 0 |
| NHC | 32,539 | 38.3 % | 0 |

Over all 72,139 pairs (sampler, TS ensemble and species) the bound never exceeded the pairing's RMSD. The largest bound
on a merged pair was 0.070 Å, against the 0.125 Å limit. The red team added 4,000 adversarial pairs and found no
violation.

**How it is computed decides whether it is a proof (red team M-1).** The planning script took square roots of the
eigenvalues of XᵀX. On a flat or linear structure that loses half the digits: an error up to 1.1e-7 Å, about 100 times
the rounding margin below. On 4,000 nearly flat pairs built 3e-9 Å under the limit, that form skipped 1,442 that the
pairing merges. The direct SVD skipped none.

TJ, 12-13, Q-L2: "A: replace it (Rec)".

## Decision (supersedes ADR-0106; amends ADR-0098 decisions 4 and 7)

1. **The pre-filter is the RMSD lower bound above** (amends ADR-0098 decision 4). Before pairing two structures at a
   merge-deciding site, compute the bound. If it exceeds the site's RMSD limit by more than **1e-9 Å**, the pair is not
   the same structure and is not paired. Otherwise the pairing decides, as before.
2. **The singular values come from a direct SVD of the centred coordinates:**
   `numpy.linalg.svd(centred, compute_uv=False)` on the kept atoms. **Forming XᵀX (or XXᵀ) and taking square roots of its
   eigenvalues is forbidden,** however much faster it is. A property test holds a nearly flat pair just under the limit
   that the eigenvalue form would skip.
3. **1e-9 Å covers rounding only.** It is not a tolerance and is never tuned. A direct SVD's error was measured at 6e-15 Å.
4. **Where.** On at the five merge-deciding sites: species dedup, conformer pool pre-dedup, TS sampler pre-dedup, the
   refine-level merge and the TS-ensemble merge. Off for the recorded `rmsd_to_seed` and for both mirror checks.
5. **Energy is never read** (ADR-0044, ADR-0097). The displacement limit D is not read either: the pairing applies it.
6. **No merge changes.** The merge lists are byte-identical with and without the filter, so `DEDUP_RULE` stays 2 and no
   stage key moves.
7. **The record (amends ADR-0098 decision 7).**
   - `pairs_prefiltered` counts the skipped pairs and is left out at 0.
   - `prefilter_moment_tolerance_rel` is never written again. It stays in the model so that a v0.10.5 record still
     loads and writes back unchanged.
   - A pair the pairing would have refused may now be skipped first. So compared + refused + skipped, not compared +
     skipped, equals the number of pairs offered.
8. **Removed:** the 0.061 tolerance, the small-moment floor and the moment functions that only the old filter used.

## Consequences

- The saving is real and small: about 2 minutes per ensemble case, projected, on jobs of 57 to 130 minutes. Slice 02
  measures it and reports it as measured.
- The code gets simpler: one formula with a proof replaces a tolerance, a floor and a filter that never fired.
- A wrong skip on any replay or test means the implementation is wrong. It is stop-and-report, never a wider margin.
- The bound can be far below the true RMSD, because two different shapes can share singular values. That costs a
  pairing and never a merge. A structure and its mirror image always have a bound of 0.
- Dropping the filter (option B) also needed a lore change and would have kept the cost. Comparing the old
  mass-weighted quantities directly skips only 0.1 / 17.9 / 0.8 % of sampler pairs (CPA / Ru / NHC), so it was not taken.

## Status

PROPOSED by resolve at the v0.10.6 compile (2026-12-13, session 2). Slice 02 of mission OPR.0.10.6 builds it. ADR-0106
stays binding until TJ approves this one. The push waits for that approval.
