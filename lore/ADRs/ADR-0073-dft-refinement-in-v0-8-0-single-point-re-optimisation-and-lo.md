## Context

TJ chose Q-B3 C: "full DFT TS refinement (P-RFO on DFT Hessians) on TS1a_n is the v0.8.0 acceptance
… MEASURE-FIRST … don't silently downgrade". Resolve measured (v0.8.0 PM4) the lowest UMA member of
TS1a_n refined at M06-2X/6-31G(d) Cartesian d: P-RFO converged in 4 steps (218 s), one imaginary
mode (−380 cm⁻¹), ΔG‡(1 M) 16.86 kcal/mol, every command ≤ 219 s and ≤ 1.7 GiB host RAM. In one
process, UMA's model load after a DFT engine reached a 6 GiB cap (PM3).

## Decision

- Three refinement kinds: `single_point` (G = E at the level + the opt level's G correction),
  `reoptimize` (species, re-deduplicated), `ts_refine` (P-RFO from the previous level's TS, seeded
  with the level's exact Hessian, then a frequency). `only_lowest_bool` refines the lowest member; it
  is what v0.8.0's acceptance uses.
- DFT gates in v0.8.0 are convergence, one imaginary mode and the TS identity core; windows are
  reported. `hessian_method` is recorded per Hessian call. `max_wall_time_s` is set explicitly.
- A failed refinement marks the node failed and never takes the lower level's energy.
- A plan mixing a UMA level and a DFT level runs as two commands on one store, so the DFT command
  never loads UMA (lazy engines, store as checkpoint).

## Consequences

- Q-B3 C is met as written, with no downgrade.
- A full K-member DFT ensemble costs about K × 5 min on this host, one member per command.
- Refines ADR-0047 (gates) and ADR-0041 (Cartesian d).
