## Context

ADR-0035 (CANON) gates a TS's identity on "forming-stretch overlap ≥ 0.50" of the imaginary mode, with the
phase and forming-distance checks. ADR-0047 (CANON) gates GFN2 on the same identity core; the scheduler's
GFN2 core-only gate reads `validation.options.min_forming_stretch_overlap` (`orchestrator/scheduler.py`).
ADR-0077 (PROPOSED) made the forming-distance window a measured per-TS value and kept the overlap global.
ADR-0035's context gives the C–C cutoff as "1.976 Å"; the code's value is 1.97 Å.

Two metal families fail the global 0.50 at real saddles:
- **Ru [2+2] (v0.10.3, Martínez & Trzaskowski 2022).** Measured with eta's own validator on UMA Hessians:
  TS_trans 0.474 (SI geometry) and 0.420 (UMA-optimised), TS_cis 0.511 (SI). With one forming C–C pair, the
  four light ethene H carry about 44 % of the Cartesian mode's norm (sp² → sp³ pyramidalisation) and only
  25–30 % lies on the forming pair, so a one-pair overlap is capped near √0.25–0.30 ≈ 0.50–0.55 even at a
  real saddle. The motion on the pair itself is well aligned with the stretch (cos 0.84–0.86).
- **Pd oxidative addition (v0.10.7, Melvin 2017).** The Pd–O forming-stretch overlap is 0.007–0.022 at all
  three TSs; the mode is the C–O bond breaking.

## Decision (amends ADR-0035 and ADR-0047; extends ADR-0077 to the overlap)

1. **A per-TS overlap threshold.** A TS template binding may set `min_forming_stretch_overlap` (0 < x ≤ 1;
   omitted = the global 0.50, plan digests unchanged). It is set from measured overlaps by a written rule:
   the lowest measured reaction-mode overlap, minus 0.05, rounded down to 0.05. It applies at **every level
   of the plan** (UMA and GFN2), because the GFN2 identity core reads the same option (TJ Q-F6, "All levels +
   stop rule (Rec)").
2. **A two-sided stop rule, never a re-tune.** The threshold must lie ≥ 0.05 below every measured
   reaction-mode overlap and ≥ 0.03 above every measured non-reaction real-mode overlap, over every measured
   geometry of that TS. A run or a measurement that breaks either side is stop-and-report to the lead and
   TJ; the value is never changed to make a run pass.
3. **Ru (TJ Q-F5 A, "Per-TS threshold 0.35 (Rec)").** 0.35 on TS_trans and TS_cis. The pre-compile margins
   allowed [0.343, 0.370].
4. **Pd (TJ Q-J4 A; built in v0.10.7, which cites or extends this node).** An additive `breaking_bonds` on
   the TS template; P-RFO's first-step mode pick and the overlap use the signed reaction vector (forming pairs
   contract, breaking pairs extend), for a TS that also sets its per-TS share and threshold; the distance window and the in-phase check stay forming-only. The
   per-TS threshold of item 1 applies (0.35 on the three Pd TSs from signed overlaps 0.43–0.56). TJ also
   ruled (Q-T1, "Each bond must move right (Rec)"; Q-T2, "Per-TS (Ru rule)") that every declared bond must
   move the declared way with a minimum share of the motion, that share set per TS by the same rule, and
   each per-TS share and threshold is approved by TJ on a page before anything compiles on it.
5. Every TS member, TS unit record and `ts_review` row records the threshold used, the reaction overlap and
   the highest non-reaction overlap.
6. The global 0.50 stays the default for every TS that does not set the field, and no organic default
   changes. The phase, mode-count and active-core KE checks are unchanged (KE fraction ≥ 0.60 measured
   0.81–0.92 on the Ru TSs), so the check is narrowed, not removed.
7. The C–C cutoff in ADR-0035's context reads 1.97 Å (the code's value), not 1.976 Å.

## Consequences

The Ru release (v0.10.3) does not push until TJ approves this node through `/hyper-lore-approve`. A
later family may read the per-TS field only through items 1–2, with its own measured basis and TJ's page
approval; it is not a general escape hatch. The metal identity rule of v0.10.4+ starts from the norm-share
finding above (a mass-weighted or heavy-atom overlap is a global design question, not this node's).
