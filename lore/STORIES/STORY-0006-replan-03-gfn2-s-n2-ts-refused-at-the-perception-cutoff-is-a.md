Planned: slice 03 (sn2-case-run) of release-0.10.5 proves the charged S_N2 case end to end on UMA and GFN2, with a fail-closed acceptance record and a Phase 3 TS table for TJ.

What forced the replan: the GFN2 S_N2 saddle (C-Cl 2.211 A, under the 2.23 A perception cutoff) perceives the breaking partner Cl0 as bonded to C1. Cl0-C1-Cl2 is then collinear, the face descriptor's volume is 0, and the GFN2 ts is refused seed:face_undetermined on every template. The saddle itself is right (-432.0 cm-1, D3h). UMA, at 2.320 A, is unaffected.

What changed (mission R-12, lead ruling 12-10, option A): GFN2 is report-only (Q-K3), so the refusal is accepted as a recorded finding and reported on the Phase 3 page with the saddle's imaginary mode, both C-Cl distances and the perceived graph. UMA keeps every requirement. No src fix in v0.10.5, because the face descriptor sits on the seed path of every shipped case; slice 07 records it as a known issue and flags it for v0.10.6 planning.

Why it matters: a perception cutoff can silently remove a report-only result, so the cutoff-adjacent face descriptor is a defect to fix, not a footnote.
