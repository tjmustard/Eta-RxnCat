## Context

ADR-0094 (CANON) item 4 specifies G-E: for a TS that declares breaking bonds, the TS mode pick and the identity
overlap use the signed reaction vector, and every declared bond must move the declared way.
- TJ Q-T1: "Each bond must move right (Rec)".
- TJ Q-T2 C: "Per-TS (Ru rule)".

It was not built: `breaking_bonds` fed only the identity exemption (ADR-0095). Form/break TSs need it: the v0.10.5
S_N2, then Ir, Pd and Ni.

On 12-08 (~15:00Z) TJ gave the v0.11.0 TS rule: "We should be scoring all bonds and in the correct coordinate
system."

TJ, Q-K1 (12-10 ~04:20–04:40Z): "A as drafted (Rec)". G-E is built in v0.10.5.

TJ marked the S_N2 page (12-10 ~03:50Z) "1A 2A 3A 4A":
- 1A: signed overlap 0.85, per-bond score 0.70, noise band 0.02;
- 2A: the per-bond score in Cartesian coordinates.

`optimize/prfo.py`'s bytes are the optimizer identity of every cached `ts_opt` row (red team H-1).

## Decision

1. **Its own opt-in module.** G-E's mode pick lives in `optimize/prfo_bond_motion.py`, on ADR-0101's pattern.
   - `prfo.py` is not edited.
   - The switch enters the `ts_opt` key (`opt.initial_mode` plus the module's source sha) only when a template opts
     in.
   - The per-TS values are verdict-only and never keyed.
2. **Opt-in:** a template declares `breaking_bonds` and sets both `min_forming_stretch_overlap` and
   `min_bond_motion_score`. Partial opt-in is a bind error.
3. **The pick:** P-RFO's first step uses the signed vector: forming pairs contract, breaking pairs extend, unit per
   pair, equal weight.
   - The seed search and refine use it with the base 0.60 floor.
   - On an ensemble re-search under `single_negative`, ADR-0101's rule goes first, and the signed pick is its
     fallback.
4. **The measures, exact units.** d is A2's imaginary normal mode as a unit Cartesian displacement. For a declared
   bond (i, j), Δr = (d_j − d_i)·u_ij with u_ij the unit i→j vector, and s = −1 forming, +1 breaking.
   - The mode's sign is fixed so Σ s·Δr > 0 over the whole declared set.
   - **Per-bond score** = s·Δr/√2, a rate along the unit mode. For one bond it equals that bond's signed
     forming-stretch overlap (ADR-0035's measure, made signed and per bond).
   - **The signed overlap** is |⟨v, d⟩| with v the unit sum of the per-pair unit vectors.
   - **Three-state:**
     - a bond whose |score| is under the noise band is `undetermined`;
     - a negative score is `wrong_direction`;
     - a TS whose |Σ s·Δr/√2| is under the band is `undetermined`.
   - The distance window and the in-phase check stay forming-only.
5. **The per-TS values are TJ's marks.** For the S_N2: 0.85 / 0.70 / 0.02.
   - They were set from PM-C1's own saddle by ADR-0094's rule: UMA signed 0.929, per-bond 0.805; GFN2 0.905 /
     0.784; next mode ≤ 0.016.
   - So they are a **regression guard**, and the independent test is the S_N2's energy check (Q-K3).
   - The noise band is re-measured on a non-symmetric saddle before it is relied on. A band above 0.02 goes back to
     TJ, and a measurement never lowers it.
6. **How it relates to TJ's 12-08 rule.**
   - The per-bond score is the 12-08 per-bond score in Cartesian coordinates (page 2A).
   - Two differences remain for v0.11.0: the 12-08 rule uses one global cutoff with per-TS overrides, and it drops
     the positive-mode side.
   - v0.10.5 keeps per-TS values and ADR-0094 item 2's two-sided rule.
   - Recorded beside it, never gating: the forming-only overlap, the max-normalised share, the mass-weighted cosine,
     and the P-RFO-basis values. The coordinate basis is settled on these at v0.11.0.

## Consequences

- No shipped key or record moves. CPA's `breaking_bonds` stays identity-only.
- A form/break TS can fail for a bond moving the wrong way or not at all: the H-3 heterolysis case.
- Ni's three-centre reductive elimination may need another weighting. That is decided at Ni's planning from the
  recorded forming-only and signed values.

## Status

PROPOSED by resolve at the v0.10.5 compile (2026-12-10). Slice OPR.0.10.5.2 builds it; OPR.0.10.5.3 uses it. Relates
to ADR-0094 (builds item 4), ADR-0034 (the signed pick is a further exception on opted-in templates), ADR-0035 and
ADR-0101. Superseded by v0.11.0's TS rule when that lands.
