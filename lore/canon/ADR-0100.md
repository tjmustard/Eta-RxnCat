The selectivity scorer may compute kind `ee` over multi-member TS ensembles. It does so only when every scored pathway's members were each checked for their absolute face by a declared `orientation_centers` set. Without that check, ee over a multi-member pathway stays refused, and the refusal names F8 and DV-08. Single-member ee is unchanged, byte for byte.

**What ensemble ee is.** It uses the same Boltzmann sum that de and regio already use, with no new weighting:
- per pathway, `G_p = -RT ln sum_i g_i exp(-G_i/RT)` over the kept members (`selectivity.py` `_pathway_free_energy_hartree`, ~52-59);
- then `ddG = G_minor - G_major`, `r = exp(ddG/RT)` and ee `= 100 (r - 1)/(r + 1)`.

Before this decision, the only ee-specific code was the guard (~93-97). It refused ee when any pathway had more than one member.

**Why the guard existed, and what now covers it.**
- **The risk (v0.6.0 RedTeam F8, `docs/prd/v0.6.0/design/RedTeam_Report.md:44`):** with ensembles and `kind="ee"`, a mirror-image TS conformer belongs to the other enantiomeric pathway, and nothing assigned members to the right pathway.
- **Resolve's code reading (12-09, at `591cfb1`):** this was still true for every v0.10.4 plan.
  - The face check (`ts_ensemble.py` ~1124-1131, through `forming_bond_configuration` in `conformers/ts_sampler.py` ~193-269) runs on every member. When both forming-bond ends are defined, it compares `sign V_i * sign V_j`, which a reflection leaves unchanged.
  - Measured on CPA's SI seeds: TS-1-major and TS-1-minor both give face `(-1,)`, while their absolute end signs are opposite.
  - The identity gates (ADR-0035, ADR-0094, ADR-0095) compare bond graphs only.
  - The dedup (ADR-0098) uses proper rotations, so it never merges a mirror image. It does not assign one to a pathway either.
- **The cover:** the existing absolute check, `orientation_centers` (`ts_ensemble.py` ~1133, `_orientation_signs` ~504-524). It takes the signed volume at each declared centre over its three lowest-index seed neighbours, and a member whose signs differ from the seed's is excluded as `orientation_mismatch`.
  - It runs on every sampled member at every level the ensemble searches.
  - v0.10.4 declares it for CPA (`[5, 10]`) and NHC (`[3, 71]`) in their ensemble plans.
  - On CPA's SI seeds, the volumes are -2.35/-2.78 Å³ (major) and +2.29/+2.75 Å³ (minor).
- **The near-flat rule (added 12-09): ε = 0.5 Å³, absolute, at every declared orientation centre.**
  - **The problem.** Before this rule, `_orientation_signs` took `np.sign` of the volume with no threshold (`ts_ensemble.py` ~522-523). A centre flattened at the TS could give a sign that is float noise, and `sign(0) = 0` excluded the member as `orientation_mismatch`, with no label saying why.
  - **For a member.** If `|V| < ε` (strict) at any centre, the member is excluded as `orientation_ambiguous`, with each such centre and its |V| recorded. This test runs before the sign comparison. An ambiguous member is excluded and labelled, never kept silently and never dropped silently.
  - **For the seed.** If `|V| < ε` at any centre, the ensemble fails `seed:orientation_ambiguous`.
  - **At exactly ε,** the member is not ambiguous.
  - **Basis.** CPA's SI seeds have |V| 2.29–2.78 Å³ over the check's own frames, so ε is about 20 % of the smallest. It is one value, not a plan field.
  - **Many members inside ε** is reported to the lead as a finding, with counts per pathway. It is not tuned away; ε changes only on TJ's word. Slice 06's reruns measure every CPA and NHC member's |V| at each centre.
  - TJ, 12-09 ~02:15Z, verbatim, via the advisor: "A: absolute 0.5 Å³ (Rec)".

**Scope.**
- The plans keep `selectivity_kind: ee`.
- The scorer is told whether the absolute check covered every scored pathway, i.e. whether the chosen template of each pathway's node declares non-empty `orientation_centers`.
- No record field changes.
- `run_selectivity` (the v0.6.0 slice 07 composer) declares no centres, so it keeps the refusal.

**Basis:**
- TJ, 12-09 ~02:00Z: "(b) allow ee over ensembles". CPA is a chiral phosphoric acid, so a de or regio label would be false. Boltzmann-weighting each diastereomeric TS's conformers before the ee is standard (TJ). Each member's G is quasi-RRHO: Grimme, S. *Chem. Eur. J.* 2012, 18, 9955–9964, DOI 10.1002/chem.201200497.
- TJ, 12-09 ~02:05Z, on resolve's F8 options: "A: turn the existing check on".
- DV-08 (v0.6.0): the single-member restriction it replaces.
- TJ, 12-09 ~02:00Z: "Show me the structures when they're ready so I can look at their vibrational modes and the faces that they are reacting on to determine if there's any scrambling of an antiomeric excess". His review of the CPA and NHC members gates the v0.10.4 push. If he finds scrambling that the check missed, this decision is reworked first.

**Not covered.** No check verifies the catalyst's own stereo elements (CPA's axis, NHC's stereocentres). Inverting them needs a bond-breaking-scale barrier, which conformer sampling does not cross; the graph gates would not see it either. This is recorded, not gated.
