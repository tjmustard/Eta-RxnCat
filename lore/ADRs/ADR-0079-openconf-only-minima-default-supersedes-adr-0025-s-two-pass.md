## Context

TJ, v0.10.0 Q-N2: "B: openconf only", accepting that butadiene-type dienes lose their s-cis shapes, with: "Please record that as a Known issue and in the CHANGELOG's Breaking section." ADR-0025 (CANON) requires two ETKDGv3 passes on the default path because the experimental torsion preferences never sample the s-cis class (0/40 for 1,3-dimethoxybutadiene; the torsion-free pass gives 24/40).

Resolve measured (PM10, 2026-12-03; openconf 0.0.21, rdkit 2026.9.2, seed 42): openconf gives 0 s-cis members on Tier 1's species in all 35 preset × window pairs (windows 12–100 kcal/mol), and still 0 uncapped. The cause is openconf's torsion rule `crystalff_205` (`[CX3H2:1]=[CX3:2]!@;-[CX3:3]=[C:4]`), which allows that rotor only 180°. The gauche s-cis MMFF minimum is 1.31 kcal/mol above s-trans. Widening that one rule to {180°, ±40°} through openconf's public `torsion_library=` argument recovers 4–8 s-cis members per run.

## Decision

- The minima default is openconf only (`ConformerOptions.sampler = "openconf"`): seeds first and never removed, then openconf members (`origin="openconf"`), then eta's own pre-dedup.
- This **supersedes ADR-0025's sentence that the default pool comes from two ETKDGv3 passes.** The two-pass path stays, unchanged, as `sampler: etkdg` and as the organic fallback.
- Kept from ADR-0025: eta's own proper-rotation dedup over graph automorphisms with H (never `pruneRmsThresh`, never a reflection); per-conformer mirror degeneracy; seeds match the SMILES and are never removed by pre-dedup.
- s-cis loss under the default is a Known issue and a CHANGELOG Breaking item; a test asserts 0 s-cis under openconf and > 0 under etkdg, so a fix is noticed.

## Consequences

- Tier 1's s-cis assertion is dropped (TJ Q-T1 B) and a reported s-cis-vs-window row replaces it.
- A keyed diene torsion supplement could restore the class; that is TJ's open choice (Q-T1b), not part of this decision.

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
