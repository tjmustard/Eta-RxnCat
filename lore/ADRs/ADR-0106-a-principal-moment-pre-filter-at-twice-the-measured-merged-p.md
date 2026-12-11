## Context

ADR-0098 (CANON) decision 4 runs one exact pairing at every dedup site, with no shortcut beyond count-first.
Decision 7 records what each run did.

In v0.10.4, dedup took 14.9 % of NHC's and 29.7 % of CPA's job wall time. The pairing costs 23–49 ms per pair.

Resolve's PM-D1 (12-10, worktree `ee61631`, job `eta-pmd1`) replayed the six v0.10.4 sampler blocks (all reproduced
exactly) and 40 ensemble merges. It recorded each pair's relative principal-moment difference,
max_k |I_k^a − I_k^b| / max(I_k^a, I_k^b), mass-weighted over the pairing's own atoms.
- **The largest difference over every merged pair: 0.0306.**
- At twice that (0.061), the filter skips no merged pair.
- It would skip 58.8 % (Ru), 19.7 % (NHC) and 32.7 % (CPA) of pairings.
- The projected shares are 2.5 / 12.0 / 17.4 %.

TJ, Q-K2 (12-10 ~04:20–04:40Z): "A + C (Rec)". Add the moments pre-filter at 2× tolerance, and profile and speed up
the pairing. If there is no speedup, the shares are reported as measured, not tuned.

## Decision

1. **The pre-filter (amends decision 4).** Before pairing two structures, compare their principal moments of
   inertia: mass-weighted, about the centre of mass, over the pairing's own atoms (free-rotor H left out).
   - If the relative difference exceeds the tolerance, the pair is **not the same** without pairing.
   - Otherwise the pairing decides, as before.
   - Moments are invariant to rotation and atom permutation, so the filter needs no pairing.
   - Small-moment floor (slice 06, builder; corrected in fix round 1): a component whose larger moment is below M × r² / 0.061 does not count toward a skip. A near-linear structure's smallest moment is noise of about δ = M × r² between copies within the site's RMSD r, and a component of size I reads as a relative difference of up to δ / I, which exceeds 0.061 whenever I < δ / 0.061. M is per pair, the mass of the pairing's own atoms, so the floor scales with the structure (77.3 amu·Å² for I–C≡C–C≡C–I at r = 0.125 Å). It can only make the filter skip less.
   - It is a measured bound, not a proof: a 0.125 Å RMSD does not cap the moment difference in general. The safety
     rests on decision 2's measurement and its stop rule.
2. **The tolerance is measured, not chosen:** 2 × the largest relative difference over every merged pair in the
   measured set, so 0.061 from PM-D1.
   - It is one constant and changes only through a new ADR with a re-measure.
   - A merged pair above it in any later replay is stop-and-report.
3. **Energy is never a skip** (ADR-0097, ADR-0044). The filter uses geometry only.
4. **The merge lists are byte-identical** to the unfiltered pairing on every stored block. This is the slice's proof.
5. **Recorded (amends decision 7):** `pairs_prefiltered` and the tolerance on each ensemble, species and sampler run,
   omitted at 0 so older records keep their bytes.
6. **Profiling and speeding up the pairing** (Q-K2 C) change no verdict. A null speedup is reported as such.

## Consequences

- Ru's dedup share falls well under 10 %.
- NHC and CPA fall, but on PM-D1's projection stay above 10 % with the filter alone. Whatever the profiling yields is
  reported as measured.
- A filter that never rejects a true merge on the measured set could, in principle, reject one on a new ensemble
  whose same-structure pairs differ more in their moments. The factor 2 and the stop rule bound this.

## Status

PROPOSED by resolve at the v0.10.5 compile (2026-12-10). Slice 06 of mission OPR.0.10.5 builds it (compiled in batch
2). Amends ADR-0098 decisions 4 and 7 (red team M-6).
