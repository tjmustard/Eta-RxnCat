## Context

**Lineage.**
- **Supersedes ADR-0096** (CANON). Its heavy-only fallback is replaced. Two of its clauses are restated below and kept:
  - the chunked, byte-identical `min_rmsds` (its item 3);
  - "the species path keeps the cap" as it applies to the tables that remain.
- **Amends ADR-0044** (CANON): its automorphism clause only. The 0.125 Å threshold, face equality and the > 0.05 kcal/mol merge flag are unchanged.
- **Amends ADR-0092**: the TS sampler's own table.
- **Amends ADR-0083**: only the clause "dedup uses H-suppressed automorphisms and heavy-atom RMSD". The thermo σ clause is unchanged.
- **Unchanged:** ADR-0095 identity and the ADR-0097 window.

**TJ, 12-07 12:28Z (the DO):** "eta: new ADR = graph equivalence classes (from the seed graph, once per ensemble) + best-fit pairing within classes (iRMSD-style, proper rotations only) + max-atom-displacement check, everywhere incl. metals; tests: NHC, Ru TS_cis, one 150+ atom OH case, metal hard cases (η5-Cp, η2, hydride, agostic); done = new ADR for my approval + before/after page".

Earlier the same day:
- 12:12Z: keep polar H;
- 12:15Z: "It's less about charge or element and more about equivalent and non-equivalent";
- 12:17Z: "Include metal path (Rec)".

TJ's later answers on 12-07:
- **Q-D1 A:** D is the data midpoint.
- **Q-D3 B:** the mirror check moves too, next version.
- **Q-D4 B-then-A:** benchmark sets first, else generated structures.
- **Q-D5 A:** B is measured.
- **Q-RT1 B:** fail-safe singletons.
- **Q-RT2 A:** no parity.
- **Q-RT3:** keep the midpoint, plus `in_gap`.
- **Q-RT4:** keep B-then-A, plus int4atrans.
- **Q-D6 A** (after slice 08 found the 6-atom ends crossing): "A: 0.781 Å (Rec)", the midpoint of the gap measured over pairs RMSD would merge.

TJ's answer on 12-08:
- **The rotor rule, b′ (12-08 ~00:45Z).** The advisor's page found that 74 of NHC's 86 new splits were the three H of one tolyl methyl (C100) at different angles. TJ, verbatim: "Methyl decision and page reviewed. Looks good." and **"b′: contact test, D 0.781 (Rec)"**. The option he chose read: "Free-rotor CH3/NH3/SiH3 H atoms (no second contact) leave the comparison. D stays 0.781, so a 30° hydride turn still counts as the same structure, as you chose. New slice 11, about half a day."

Licence hard rule: 12-07 12:39Z.

**Today:**
- dedup searches graph automorphisms for the lowest RMSD:
  - with H, under the 100,000 cap;
  - heavy-only for a metal graph (ADR-0083) or over the cap (ADR-0096).
- On the heavy-only basis, a structure that differs only in a non-equivalent H (a rotated OH, a single NH, NHC's transferring H86) scores RMSD ≈ 0 and merges.
- All-H is costly. NHC's TS graph has 1,990,656 automorphisms and Ru's 1.7 × 10⁹. CPA's 95-start pre-dedup over 65,536 took 1,987 s and 10,351 MB (resolve M-6c, 12-06).
- RMSD dilutes one moving atom: d/√N. An OH 120° step (1.59 Å) falls under 0.125 Å once N > 163.

**Method sources.** Licences were checked before anything was read.
- **Permutation-invariant RMSD:** P. Pracht, *J. Chem. Inf. Model.* 2025, 65 (9), 4501–4511, DOI 10.1021/acs.jcim.4c02143. Its code (CREST, `pprcht/irmsd`) is LGPL-3.0-or-later and is not read.
- **Exact hierarchical node assignment (HNA):** J. M. Vásquez-Pérez, *J. Chem. Theory Comput.* 2026, 22 (12), 6118–6127, DOI 10.1021/acs.jctc.6c00545; open preprint DOI 10.26434/chemrxiv.10002011/v8 (ChemRxiv DOIs carry the version; Crossref links versions v1, v2 and v6–v8 to the article as its preprint, checked 12-07).
  - Its code (`qcuaeh/molalignlib`, and the SI code archive) is GPL-3.0 and is not read.
  - Only the published pseudocode is used: SI 3, S1–S3 and Figure S1 (TJ, 12-07: "Yes, PDF only (Rec)").
- **Kabsch fit:** W. Kabsch, *Acta Cryst. A* 1976, 32, 922–923, DOI 10.1107/S0567739476001873.

eta is MIT/BSD, so this is a clean-room implementation from those publications. No iRMSD, CREST, molalignlib or FlashRMSD source is read, copied or linked. The Eta_Scripts/nMap clean room also binds.

## Measured before compile

The figures below are the prototype's, unconstrained variant: evidence only. TJ approves on slice 08's re-measurement of the implemented function.
- **Method:** resolve 12-07, Hungarian per class, single start, no graph constraint.
- **Graph:** the promoted UMA saddle's perceived bonds plus the forming pairs.
- **Data:** resolve's stored CREST blocks.

| Data | Starts | Pairs < 0.125 Å | Largest atom move in such a pair | Kept | Today |
|---|---|---|---|---|---|
| NHC TS5RR | 165 | 246 | 0.54 Å | **76** | **45** (heavy-only) |
| CPA TS-1-major | 95 | 768 | 0.51 Å | 17 | 17 |
| Ru TS_cis (kept starts) | 24 | 0 | n/a | 24 | 24 |
| Ru TS_trans (kept starts) | 13 | 0 | n/a | 13 | 13 |

- **Cost:** about 0.2 ms per pair.
- **Kept counts** are the same for any displacement limit from 0.5 to 1.25 Å.
- **Mappings without a graph constraint:** 178 of Ru's 354 were not graph automorphisms (H paired across methyls). This is why consistency is built in (HNA), not checked afterwards.

## Decision

1. **One reference graph, used once.**
   - **TS sites:** the converged seed's (`seed_final`) perceived bonds united with the template's forming pairs. The TS sampler's pre-dedup and the ensemble's dedup both use this graph.
   - **Species:** the input structure's perceived graph.
   - The graph is built once per ensemble, species or sampler run. Members are never re-perceived for dedup; ADR-0095 still judges each member.
   - H are explicit. Atoms are labelled by element. Charge, spin and bond orders do not enter.
2. **Exact graph-consistent assignment (HNA), proper rotations only.**
   - **(a) Partition.** Partition atoms by element, then refine by neighbour signatures until stable (S1).
   - **(b) Assignment tree.** Build an assignment tree once (S2). A choice propagates by refinement to every atom it constrains. Unconnected choices become independent branches.
   - **(c) Exact minimum per orientation.** For a fixed orientation, take the exact minimum summed squared distance over graph automorphisms, by depth-first search over branches, adding the independent branches together (S3). The mapping is an automorphism by construction:
     - t-Bu H never cross methyls;
     - Cp C–H move together;
     - ring flips stay consistent.

     The property is asserted on every mapping.
   - **(d) Iterate.** Alternate Kabsch alignment with (c) until the mapping is stable (Figure S1). Stop at 50 iterations at most; at the cap, return the best mapping seen and record `capped`.
   - **(e) Deterministic starts.** Use these starts, not the paper's random rotations:
     - the identity (always valid);
     - the 4 proper inertia-axis sign sets;
     - the 90° rotations about the third axis, when two principal moments are within 1 %.

     Keep the lowest.
   - **(f) No local parity (Q-RT2 A).** An automorphism plus a proper rotation is the physical answer. Further restriction only splits real duplicates.
     - Enantiomers are excluded by proper rotation.
     - Designated stereocentres are excluded upstream (`orientation_centers`).
3. **Same structure only if all of these hold:**
   - RMSD over every atom, H included, < 0.125 Å (ADR-0044). The one exception is the free-rotor H of decision 8, which leave the comparison;
   - the largest single-atom displacement after the fit < **D**, over the same atoms;
   - for TS members, ADR-0044's face equality.

   Each site keeps its current comparison operator.

   **D (Q-D1 A, Q-RT3, Q-D6 A)** is the midpoint between two measured ends. Each end is taken only over pairs whose RMSD is under 0.125 Å, because D decides only those:
   - the largest single-atom displacement of a duplicate pair on the stored blocks;
   - the smallest displacement of a real distinct hard-case pair, with each hard case set in a rigid frame of about 100 atoms so that the fit cannot absorb the move.

   Both ends, D and the frame construction are recorded.
   - **D = 0.781 Å, by TJ's word (Q-D6 A: "A: 0.781 Å (Rec)"; kept by b′: "b′: contact test, D 0.781 (Rec)").** It was set as the midpoint of 0.536 Å (NHC TS5RR) and 1.026 Å (the agostic H opened, in a 99-atom frame).
   - **The ends under the rotor rule (decision 8),** measured by resolve on 12-08: the lower end is **0.507 Å** (CPA TS-1-major, pair 41/53, atom 82, RMSD 0.124 Å; CPA has no rotor, so its end is unchanged). The old 0.536 Å end was an NHC C100 rotor H; NHC's own end is now 0.426 Å. The upper end stays **1.026 Å**. D = 0.781 Å lies inside that gap, and no block count depends on D anywhere from 0.508 to 1.026 Å. The formula would now give 0.767 Å, but D is not re-derived: TJ kept 0.781.
   - **What this decides:** a hydride turned 30° in the frame (0.774 Å) merges. The OH rotamer (1.625 Å), the agostic case and a 45° hydride (1.145 Å) stay separate.
   - **Why the ends are taken this way:** in a 6-atom model the fit rotates the whole model to absorb a hydride's move (0.321 Å). RMSD already separates that pair, at 0.211 Å in the model and 0.219 Å in the frame.

   Each merge records `displacement_margin`. A merge whose displacement exceeds the lower end (**0.507 Å** under the rotor rule) is flagged `in_gap`; slice 06 stops and reports it.
4. **Everywhere.** One function serves five sites:
   - the TS sampler's pre-dedup;
   - TS ensemble dedup;
   - refined ensembles;
   - species dedup (`conformers/dedup.py`);
   - the species pool pre-dedup (`conformers/generate.py` `_pre_dedup`).

   Metal and non-metal graphs alike. There is no automorphism enumeration, no cap and no fallback in dedup.
   - `include_h_in_rmsd` is accepted and inert for dedup, and recorded when false.
   - **Count first:** nothing is built below two structures, so seeds-only and one-state paths are unchanged.
5. **Uncertain graph: fail safe (Q-RT1 B, Q-D5 A).**
   - **Heavy pairs:** a non-H pair within **B** of the perceiver's cutoff (covalent-radius sum + 0.45 Å) on either side marks its atoms uncertain. This applies to metals and forming bonds alike.
   - **H:** an H whose nearest and second-nearest heavy atoms differ by less than 2·**B_H** is uncertain.
   - Uncertain atoms become singleton classes (identity only), recorded, and the run continues. This can only split, never merge. A split double-counts by at most RT ln k for k copies, and every singleton event is reported on the page.
   - **B and B_H are measured.** Each is the largest spread of a contact distance across a sampled ensemble's members, about the reference's own value: non-H pairs for B, H–heavy pairs for B_H.
     - The source is resolve's stored blocks (M-1 Ru, M-6 NHC and CPA).
     - It is not the SI → eta-level change: Ru's 1.10 Å there is bond formation, not noise.
     - Value, rows and rule are recorded.
6. **Kept from ADR-0096.**
   - `min_rmsds` is computed in bounded chunks over the permutation axis, byte-identical to the unchunked result.
   - The automorphism tables that remain (the mirror/degeneracy check and thermo) keep the 100,000 cap. An over-cap species graph is recorded `dedup_capped` there, as before.
7. **Recorded** on each ensemble, species and sampler run:
   - basis `pairing`, D, B, B_H;
   - class count and largest class;
   - uncertain atoms;
   - starts, iterations, `capped`;
   - per merge: RMSD, largest displacement, moved atom, `displacement_margin` and `in_gap`, beside ADR-0044's ΔG and its flag;
   - the free-rotor H left out of the comparison (decision 8), and each candidate rotor refused with its reason.

   Old records' `dedup_atoms` values stay valid.
8. **Free-rotor H leave the comparison (TJ, b′, 12-08).** This is the one exception to "every atom, H included" (Q-RT2 A and the DO).
   - **A free rotor** is a C, N or Si atom with exactly four neighbours in the reference graph: three H that bond only to it, and one non-H atom. That covers CH3 (including each methyl of a t-Bu), NH3 and SiH3.
   - **Contact test.** The rotor is refused, and its H stay in, if any of its H has a second atom, other than its centre, within the perceiver's cutoff (covalent-radius sum + 0.45 Å) in the reference or in any member. Because the perceiver gives each H one bond, an agostic CH3 otherwise looks like a free methyl.
   - **Fail-safe, as in decision 5.** The rotor is also refused if its centre or any of its H is an uncertain atom.
   - **Effect.** The rotor's H take no part in the assignment, the fit, the RMSD or the displacement; every other H stays in (OH, CH2, a hydride, an agostic or bridging H). The rotor set is built once per ensemble, species or sampler run, from the reference graph and every member. Count first: nothing is built below two structures.
   - **Why.** A methyl turned 60° moves each H about 1.02 Å, almost exactly as far as the agostic opening (1.026 Å), so no D can separate them. With H counted, RMSD also splits a turned methyl on a catalyst-sized structure (Ir–CH3 turned 60° in the frame: RMSD 0.176 Å). Yet a methyl at a different angle is the same conformer.
   - **Measured (resolve, 12-08, guarded rows, D = 0.781 Å).** NHC TS5RR keeps **51** (76 without the rule; 45 for today's heavy-only code). CPA keeps 17, Ru TS_cis 24 and Ru TS_trans 13, all unchanged. On the four blocks, no rotor H has a second contact. Ru TS_cis has one rotor (centre 41) that the guard refuses, and its count is unchanged.
   - **Out of scope.** CF3 and other heavy-atom rotors stay in the comparison. They are unmeasured, because none of the four blocks has one, and they are a v0.10.5 hard case.

## Consequences

- **Released results do not move.** All nine released case plans (v0.10.3 CPA, NHC and Ru, `gfn2`/`uma`) are seeds-only, and count-first builds nothing for them. Every other committed result that ran a dedup is inventoried in slice 09, with any move named.
- **CPA's pre-dedup** drops from 1,987 s and 10.3 GB to seconds (prototype; slice 08 measures). **NHC** keeps 51 distinct starts under the rotor rule (76 without it), against 45 heavy-only.
- **Slice 08** gives TJ an offline before/after on the stored blocks with this ADR. **Slice 10** adds the frame hard cases to that page and records D = 0.781 Å on audited evidence. **Slice 11** adds the rotor rule (decision 8) to `pairing.py`, with its tests, and re-measures the page. **Slice 09** (wiring, and deleting ADR-0096's code) starts only when this ADR is CANON. **Slice 06** runs the real before/after on the approved code.
- **The mirror/degeneracy check** keeps its automorphism RMSD in v0.10.4. Moving it onto this pairing is next version's roadmap item, under its own ADR for TJ (Q-D3 B).
- **Risk: a wrong reference graph gives wrong classes.** The controls are the fail-safe guard, the single named graph, and the hard cases (η5-Cp, η2-alkene, hydride, agostic C–H, and the shipped int4atrans). A wide guard costs only recorded extra splits.
- **Risk: the rotor rule merges a real difference.** An H that interacts with something (agostic, bridging, H-bonded within the cutoff) fails the contact test and stays in. A rotor H that interacts only beyond the cutoff is treated as free. The controls are the agostic, OH and contact-test unit tests (slice 11).
