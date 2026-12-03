## Context

Under the openconf minima default (ADR-0079 as proposed), resolve's PM10 (2026-12-03; openconf 0.0.21, rdkit 2026.9.2, seed 42, one thread) found 0 s-cis members for Tier 1's `C=C(/C=C/OC)OC` at every preset and energy window. The cause was one openconf torsion rule, `crystalff_205` (`[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]`), which allows that rotor only 180°; it was not energy, because the gauche s-cis MMFF minimum is 1.31 kcal/mol above s-trans. Widening that one rule to {180°, ±40°} gave 8/10 s-cis (`ensemble`) and 4/5 (`rapid`), against 0 without it. TJ, v0.10.0 Q-T1b (verbatim): "A: Restore via supplement (Rec)".

## Decision

- eta carries a keyed torsion-library supplement `diene_v1`: openconf's default `TorsionLibrary` (public) with `crystalff_205` replaced by a rule of the same name and SMARTS, angles {180, 40, −40}, equal weights; every other rule unchanged and in order.
- It is passed only through openconf's public `torsion_library=` argument, with no fork, no vendoring and no private import.
- `openconf_torsion_supplement ∈ {diene_v1, none}` on `ConformerOptions` and `TSEnsembleOptions` defaults to `diene_v1` and is omitted from dumps at that default. It is keyed on the openconf path with its sha256, and every openconf result records `torsion_supplement` and `torsion_supplement_sha256` beside `sampler_used`.
- If openconf's library has no such rule, it fails with `openconf_torsion_supplement_mismatch`, a guard that never triggers the fallback.
- Tier 1's both-classes gate is restored on the openconf default; a test shows ≥ 1 s-cis with the supplement and 0 without.
- It covers only rotors that match that SMARTS (a single bond between sp² carbons with a terminal `=CH2`). Other conjugated rotors (dienes without a terminal `=CH2`, enones, heteroatom conjugation, aryl–vinyl) are stated as a Known issue.
- This restores ADR-0025's s-cis class on the openconf default for the dienes it covers. It supersedes the "s-cis lost / Known issue" consequence in ADR-0079's text, which was written before TJ's Q-T1b answer.
- Reporting the rule upstream to openconf is TJ's later call (polish list).

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
