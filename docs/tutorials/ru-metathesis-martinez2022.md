# Tutorial: the [2+2] step of a ruthenium-catalysed olefin metathesis

This tutorial runs Eta-RxnCat on one metal-catalysed step and compares the result with the paper that
computed it: Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720-732, DOI
[`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336). For experimental background
on how Hoveyda-Grubbs complexes initiate with ethene, see Peschek, N.; Wannowius, K.-J.; Plenio, H.
*ACS Catal.* **2019**, *9*, 951-959, DOI
[`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445); no data is taken from it.

## The reaction

The catalyst is a Hoveyda-Grubbs-like ruthenium alkylidene whose two chlorides are replaced by the
chelator bis(2-mercaptoimidazolyl)methane. The paper designed it and assessed it by calculation. In
the step run here, ethene bound to the ruthenium adds across the Ru=C bond, a [2+2] cycloaddition to
a metallacyclobutane. The ethene can react bottom-bound or side-bound, and which is lower decides
the stereochemical course.

## Why three structures

| Id | Paper's name | Structure | Role |
|---|---|---|---|
| `int4atrans` | 4a trans | ethene π complex | reactant |
| `TS_trans` | 5a‡ trans | bottom-bound [2+2] transition state, forms C1-C94 | transition state |
| `TS_cis` | 5a‡ cis | side-bound [2+2] transition state, forms C1-C95 | transition state |

All three have the same 100 atoms (C40H50N6ORuS2) in the same order and the same bond graph. Atoms
are numbered from 0 in the supporting information's order: Ru0, the alkylidene carbon C1, the ethene
carbons C94 and C95, and the chelator's S73, N75 and H79. The two transition states form different
atom pairs because the two ethene carbons swap roles. The case's files and where each is printed are
listed in `tests/e2e/data/cases/ru-metathesis-martinez2022/SOURCES.md`.

## How Eta runs a metal minimum

- A metal complex has no trustworthy SMILES, so `int4atrans` is `identity: perceived_graph`: Eta
  perceives the bond graph from the printed geometry and identifies the species by its graph key,
  `graph:04eb66afc835`.
- The run is **seeds only**: no conformer search and no embedding. Each structure starts from its
  printed geometry, one conformer, degeneracy 1.
- The audit of the bonds after optimisation is **record-only** (`topology_policy: report`). A general
  metal bond rule is not part of this release.

## Before you start

You need to run **from a source checkout**: the case data is not installed with the package. The run
needs the UMA weights and a CUDA GPU (`uv sync --extra gpu --extra mlip-uma --extra
opt-geometric`) and the xtb 6.8.0 binary (on `PATH`, or named by `ETA_RXNCAT_XTB`). From the
repository root:

```sh
. .venv/bin/activate
export ETA_CASES="$PWD/tests/e2e/data/cases"
mkdir -p ~/eta-ru-case
cd ~/eta-ru-case
```

The blocks below are the ones the case's end-to-end test runs, word for word.

## 1. Check the case

`case check` reads the case offline: every file hash and formula, every printed value transcribed
twice, every derived value recomputed, and every gate's rules and measured basis.

```sh eta-run
eta-rxncat case check "$ETA_CASES/ru-metathesis-martinez2022/case.yaml"
```

Run it **before** `case compare`. `case compare` does not apply the gate rules again: it trusts that
`case check` passed.

## 2. Run the UMA plan

The plan optimises `int4atrans`, searches both transition states from their printed geometries on UMA
(`uma-s-1p2p1`) with P-RFO (up to 300 steps), and adds a GFN2-xTB single point with the ALPB model
for toluene on each structure.

```sh eta-run
eta-rxncat run "$ETA_CASES/ru-metathesis-martinez2022/plans/uma.plan.yaml" \
  --store ru.sqlite --out run-uma
```

Both transition states are measured against `int4atrans`.

## 3. Summarise the run

```sh eta-run
eta-rxncat summary run-uma/scheduler_run.json \
  --plan "$ETA_CASES/ru-metathesis-martinez2022/plans/uma.plan.yaml" --out summary-uma
```

Besides the free energies, the summary holds a `node_energies` table with each node's electronic
energy.

## 4. Compare with the paper

```sh eta-run
eta-rxncat case compare "$ETA_CASES/ru-metathesis-martinez2022/case.yaml" \
  summary-uma/summary.json --out comparison
```

This writes `comparison/case_comparison.json` and `comparison/comparison.csv`. It exits 1 when a
gated row fails. The row of the GFN2 plan reads `missing` here, because that plan is not run.

## 5. Build the review bundle

The review bundle is an offline HTML folder. This step adds the comparison to it as the "Case study"
section.

```sh eta-run
python - <<'EOF'
import json
import os
from pathlib import Path

from eta_rxncat.casestudy import load_case
from eta_rxncat.core import SchedulerRun
from eta_rxncat.orchestrator.run_plan import load_run_plan
from eta_rxncat.review import TRAJECTORY_BYTE_BUDGET, export_scheduler_run, write_review_bundle
from eta_rxncat.store import ArtifactStore

case_dir = Path(os.environ["ETA_CASES"]) / "ru-metathesis-martinez2022"
spec = load_case(case_dir / "case.yaml")
plan = load_run_plan(case_dir / "plans" / "uma.plan.yaml")
run = SchedulerRun.model_validate_json(Path("run-uma/scheduler_run.json").read_bytes())
comparison = json.loads(Path("comparison/case_comparison.json").read_bytes())


def nodes_read(item):
    """The network nodes a comparison reads, for the rows of this run's plan."""
    if item.plan != "uma":
        return []
    return [*item.selector.from_node_ids, *item.selector.to_node_ids]


nodes = {item.id: nodes_read(item) for item in spec.comparisons}
licence = spec.licence
comparison["title"] = spec.title
comparison["licence_note"] = (
    f"Article: {licence.article} ({licence.article_locator}). "
    f"Supporting information licence: {licence.si}. "
    f"Committed from the paper: {', '.join(licence.committed)}. "
    f"Checked {licence.verified_on}."
)
for row in comparison["rows"]:
    row["node_ids"] = nodes[row["id"]]

with ArtifactStore("ru.sqlite") as store:
    data = export_scheduler_run(
        run,
        plan,
        store,
        trajectory_byte_budget=TRAJECTORY_BYTE_BUDGET,
        case_comparison=comparison,
    )
write_review_bundle(data, "bundle")
EOF
```

Open `bundle/index.html`. The output directory of a bundle must be new or empty. The bundle shows
free energies; the electronic energies are in `summary-uma` and in the comparison.

## Reading the comparison

Every ΔG, ΔG‡ and ΔΔG‡ of Eta-RxnCat on this page is a quasi-RRHO free energy (Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)). The paper's values follow the
paper's own method, below. ΔΔ is always `TS_cis` minus `TS_trans`, so a positive value favours the
bottom-bound `TS_trans`.

### Two different quantities

| | The paper | Eta |
|---|---|---|
| Geometries | B3LYP-D3/LACVP\*\* | UMA (`uma-s-1p2p1`) |
| Electronic energy | M06-D3/LACV3P++\*\* single points | UMA |
| Solvent | Poisson-Boltzmann (PBF) solvation energy in toluene, added to G | none (gas phase) |
| Thermal terms | rigid-rotor harmonic oscillator, 298 K | quasi-RRHO (Grimme 2012), 298.15 K, 1 M |

The paper's calculations used the Jaguar program (Bochevarov et al. 2013), Hay-Wadt effective core
potentials (1985), a dispersion-corrected functional (Goerigk & Grimme 2011) and the PBF solvation
model (Tannor et al. 1994; Marten et al. 1996). Its free energies are never gas-phase values. The
solvation energy alone contributes +0.44 kcal/mol to the paper's ΔG‡ from `int4atrans` to `TS_trans`
(18.94 kcal/mol, derived from the supporting information) and −0.12 kcal/mol to its ΔΔG‡ (12.59).
Read an `eta − literature` difference as a difference between methods.

### Electronic energies and what "E" means

The paper's gas-phase electronic ΔΔE‡ is 10.78 kcal/mol (derived), so Eta can compare an electronic
ordering too. The two kinds of node energy are defined differently:

- a node's **G** is the free energy of its conformer ensemble;
- a node's **E** is the electronic energy of the **member with the lowest G**.

For these one-conformer nodes both describe the same structure. For a node with several conformers
they would not.

### The gated rows

| Row | Quantity | Compared with (kcal/mol) | Gate |
|---|---|---|---|
| `K1` | UMA ΔΔG‡, `TS_cis` minus `TS_trans` | 12.59 | sign |
| `K2` | UMA ΔG‡, `int4atrans` to `TS_trans` | 18.94 | window 14.4 to 20.0 |
| `K5` | UMA ΔΔE‡, `TS_cis` minus `TS_trans` | 10.78 | sign |

A row gates only when the person has confirmed its literature value; until then `case compare`
reports it with the code `unconfirmed_not_gated`.

**A window states reproducibility, not agreement.** `K2` is UMA's relaxed barrier from `int4atrans`
to `TS_trans`; its window spans the projection at the printed geometries (18.49, not stationary
points of the UMA surface) and the relaxed value (15.91), each widened by 1.5 kcal/mol and rounded
outward. A pass says Eta reproduced its own earlier value, nothing about the paper's barrier. The
relaxed value comes from the standalone P-RFO (precompute runner, eta `e946532`).

**`K1` and `K5` check signs only.** Their basis is the projection at the printed geometries:
ΔΔG‡ +8.58 and ΔΔE‡ +6.90 kcal/mol, where the largest forces are 0.024 (`TS_trans`) and 0.010
(`TS_cis`) Eh/bohr. The margins after relaxation are smaller. One earlier pre-release comparison,
which mixes two code bases, gave about +5.4 for ΔΔG‡ and +2.4 for ΔΔE‡. Do not read the size of
either sign gate's basis as Eta's result.

### The other rows

| Row | Quantity | Compared with (kcal/mol) |
|---|---|---|
| `K3` | UMA ΔG‡, `int4atrans` to `TS_cis` | 31.53, derived |
| `K4` | ΔΔG‡: GFN2-xTB ALPB(toluene) single point plus UMA's quasi-RRHO correction (Grimme 2012), on the UMA structures | 12.59 |
| `K6` | UMA ΔE‡, `int4atrans` to `TS_trans` | 19.94, derived |

All are reported only.

### What the release's run gave

The v0.10.3 record (`docs/prd/v0.10.3/ACCEPTANCE_RESULT.json`) holds, in kcal/mol: `K1` +5.35
(literature 12.59), `K5` +2.42 (10.78), `K2` 15.92 (18.94), `K3` 21.26 (31.53), `K4` 4.80 (12.59) and
`K6` 17.12 (19.94). Both sign gates and the window pass. Eta's gap between the two transition states
is much smaller than the paper's. The free energies are quasi-RRHO (Grimme 2012, above).

The 31.53 of `K3` is a Curtin–Hammett reference (the side-bound transition
state measured from the bottom-bound π complex), not a quantity the paper states. The paper prints
31.2 kcal/mol for the side-bound barrier from its own side-bound π complex, 4a cis, which is not in
this case, so that value is only displayed.

## The transition-state identity threshold

Eta accepts a transition state only if its one imaginary mode stretches the forming bond. The
default requires a forming-stretch overlap of at least 0.50; both transition states here set 0.35.
With one forming C–C pair, the light ethene H carry about 44 % of the Cartesian mode's norm, so a
one-pair overlap is capped near √0.25–0.30 ≈ 0.50–0.55 even at a real saddle.

The value came from measured overlaps. It was set at least 0.05 below every measured reaction-mode
overlap and, at that time, at least 0.03 above every measured overlap of the other (real) modes.
v0.10.6 dropped the second limit (ADR-0110). If a run breaks the limit, the work stops and is
reported; the value is never changed to make a run pass. The other checks (one imaginary mode, atoms moving in phase, the forming
distance, the share of motion on the active atoms) are unchanged.

## Limits of this case

- **A hypothetical neutral model.** The supporting information states no charge or multiplicity. The
  case runs the neutral singlet; the size of the paper's PBF solvation energies (−2.0 to −2.4
  kcal/mol) supports a neutral species. Vertical UMA singlet–triplet gaps (a triplet single point at
  the singlet geometry) at the printed geometries are 15.5 (`int4atrans`), 19.2 (`TS_trans`) and 6.9
  (`TS_cis`) kcal/mol.
- **One conformer per structure**, seeds only: the values come from the supporting information's
  geometry. In TJ's words (2026-12-05): "For more accurate delta and delta delta G energies we
  likely need more conformations." and "A missing conformer can make or break a energy berrier
  and/or selectivity"
- **`TS_cis` closes onto the ligand.** The relaxed UMA `TS_cis` gains three ruthenium contacts to
  the ligand's N-aryl ring that the printed geometry does not have (Ru0-N25 2.82 to 2.61 Å, Ru0-C33
  2.91 to 2.18 Å, Ru0-C40 3.45 to 2.35 Å). `K1`, `K3`, `K4` and `K5` use this structure. The contacts
  are recorded, not gated.
- **σ is provisional:** each structure has more than 100000 graph automorphisms with hydrogens, so
  σ = 1 is recorded with a provisional G. The true σ of these C1 structures is 1.
- **No claim on mechanism or selectivity** beyond the rows above.

## The GFN2 plan

`plans/gfn2.plan.yaml` is not part of this tutorial, and its one row, `K1g`, is reported only. In an
earlier GFN2 optimisation of `int4atrans` the proton on N75 moved to the ruthenium, which is a
different species from the paper's, so no GFN2 barrier from that minimum is compared. Expect the
GFN2 transition states to read `missing`; in the release's run both did, and TJ confirmed the GFN2
rows as failed, an unwanted hydrogen transfer. The ALPB model of the UMA plan's single points is a
single-point correction on UMA structures, not a GFN2 optimisation.

## Ensemble (v0.10.4)

`plans/uma.ens.plan.yaml` is the tutorial plan with a CREST conformer ensemble on every transition
state. It is not run by this tutorial; its rows (`K1e` and the others ending in `e`) copy the
shipped rows' literature value, selector and gate, and read `missing` here.

- **Sampler.** CREST 3.0.2 with GFN-FF (`sampler: crest`, `crest_method: gfnff`; Pracht, P. et al. *J. Chem. Phys.* **2024**, *160*, 114110, DOI [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665-15673, DOI [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239)).
- **Frozen set.** `[0, 1, 2, 94, 95]` (Ru0, C1 and C94/C95 of the metathesis core), eta's own set (no hydrogen is added to it).
- **Window.** `crest_energy_window_kcal_mol: 8.7`, passed to CREST as `-ewin`: the largest GFN-FF to UMA re-ranking measured (6.72 kcal/mol) plus 2.0, TJ's value. It selects starts; it is never a weight, and the free energies stay UMA's, quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).
- **Drift ceiling.** A CREST start whose frozen atoms moved more than 0.50 angstrom is refused as `frozen_drift`, before the bond check.
- **`max_research`.** 10, as before.
- **Minima.** `int4atrans` is sampled by openconf (resolve found 8 samples, all with the SI graph's chemistry).
- **openconf.** Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper.

The review page shows, for each transition state, how many conformers CREST gave, how many starts were refused and why, the members kept, the window, each start's drift and CREST energy, and the flags that mark a thin ensemble.

| Row | Shipped (v0.10.3) | v0.10.4 re-run | Ensemble |
|---|---|---|---|
| K1 / K1e (ΔΔG‡, TS_cis minus TS_trans) | 5.3468 | 5.3829 | 5.6333 |
| K2 / K2e (ΔG‡ to TS_trans) | 15.9168 | 15.8800 | 15.5741 |
| K5 / K5e (ΔΔE‡, TS_cis minus TS_trans) | 2.4242 | 2.4243 | 2.4244 |
| K3 / K3e (ΔG‡ to TS_cis) | 21.2635 | 21.2629 | 21.2073 |
| K4 / K4e (ΔΔG‡, GFN2-xTB ALPB(toluene) single points) | 4.7952 | 4.8316 | 4.8316 |
| K6 / K6e (ΔE‡ to TS_trans) | 17.1186 | 17.1187 | 17.1190 |

Values are in kcal/mol. "Shipped" is the v0.10.3 release record, "re-run" is v0.10.4's seeds-only run
of the same plan (`docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.ru-metathesis-martinez2022.json`,
`engines.uma.rows.<id>.eta_value_kcal_mol`) and "ensemble" is the `eta_value_kcal_mol` of the `..e`
row in `tests/fixtures/v0.10.4/ru-metathesis-martinez2022.uma-ens/comparison.csv`. K1e, K2e and K5e
gate as K1, K2 and K5 do (sign, window [14.4, 20.0], sign) and all three pass; K3e, K4e and K6e are
reported. Every ΔG is quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

What moved:

- **K1e** rose by 0.29 over the shipped value (5.35 to 5.63): `TS_trans` gained a member 0.09
  kcal/mol above its seed that carries 0.45 of its weight, which lowers its free energy, and `TS_cis`
  gained one 1.07 above its seed with 0.14 of its weight. The gap to the paper's 12.59 stays large.
- **K2e** fell by 0.34 (15.92 to 15.57), inside its window: the same near-degenerate `TS_trans` member.
- **K5e** did not move (2.4242 to 2.4244): the electronic energies are those of the lowest member of
  each node, which is the seed.
- **K3e** fell by 0.06, **K4e** is the re-run's value to four figures, **K6e** rose by 0.0004.

Coverage, from the run records (`scheduler_run.json`, `ts_units[*].ensemble`):

| TS | CREST conformers | distinct starts | searched (`max_research`) | members kept | `lowest_is_seed_bool` | saturated |
|---|---|---|---|---|---|---|
| TS_cis | 579 | 65 | 10 | 2 (seed, crest:95) | true | yes: 10 of 65 starts searched |
| TS_trans | 758 | 59 | 10 | 3 (seed, crest:16, crest:35) | true | yes: 10 of 59 starts searched |

Every ensemble reached `max_research`, so the starts after the tenth in CREST's order were not
searched. `max_research` defaults to 10 (`TSEnsembleOptions`, `src/eta_rxncat/mapping/enumerator.py`)
and a plan can set it.

**Window and gap.** The pre-optimisation window is 8.7 kcal/mol = 6.72 (the largest GFN-FF to UMA
re-ranking measured) + 2.0. The largest re-ranking over this case's kept members is 2.99 kcal/mol
(`TS_cis` 2.99, `TS_trans` 1.75; `docs/prd/v0.10.4/measurements/window_gap.json`), well inside the
window.

**F-4 (a prediction that held in part).** Before the build, every CREST-started Ru saddle was
expected 4.6-7.2 kcal/mol above the seed at UMA, so the ensemble could equal the seed. The kept
members lie 0.09, 1.07 and 1.74 kcal/mol above their seeds, so CREST's saddles are not that far
above; but none lies below the seed (`lowest_is_seed_bool` is true for both), so the ensemble does
not find a lower barrier than the supporting information's geometry. The ensemble value moves only
through the weights of near-degenerate members. The six `TS_cis` starts the old Q-I3 positive-mode
rule flagged are one wrong-face saddle at about -495 cm⁻¹, which the face check had already
excluded; TJ ruled it a note, not a gate (Q-I3-R B, 12-08).

TJ confirmed all five Ru members (`TS_cis` 2, `TS_trans` 3) on the Phase 3 page of 2026-12-09.

## References

- Martínez, J. P.; Trzaskowski, B. *J. Phys. Chem. A* **2022**, *126*, 720-732. DOI
  [`10.1021/acs.jpca.1c09336`](https://doi.org/10.1021/acs.jpca.1c09336).
- Peschek, N.; Wannowius, K.-J.; Plenio, H. *ACS Catal.* **2019**, *9*, 951-959 (background). DOI
  [`10.1021/acscatal.8b03445`](https://doi.org/10.1021/acscatal.8b03445).
- Hay, P. J.; Wadt, W. R. *J. Chem. Phys.* **1985**, *82*, 299-310. DOI
  [`10.1063/1.448975`](https://doi.org/10.1063/1.448975).
- Goerigk, L.; Grimme, S. *Phys. Chem. Chem. Phys.* **2011**, *13*, 6670. DOI
  [`10.1039/c0cp02984j`](https://doi.org/10.1039/c0cp02984j).
- Tannor, D. J. et al. *J. Am. Chem. Soc.* **1994**, *116*, 11875-11882. DOI
  [`10.1021/ja00105a030`](https://doi.org/10.1021/ja00105a030).
- Marten, B. et al. *J. Phys. Chem.* **1996**, *100*, 11775-11788. DOI
  [`10.1021/jp953087x`](https://doi.org/10.1021/jp953087x).
- Bochevarov, A. D. et al. *Int. J. Quantum Chem.* **2013**, *113*, 2110-2142. DOI
  [`10.1002/qua.24481`](https://doi.org/10.1002/qua.24481).
- UMA: Wood, B. et al. UMA: A Family of Universal Models for Atoms. *Adv. Neural Inf. Process.
  Syst.* **2025**, *38*, 143528-143564. DOI
  [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310).
- OMol25: Levine, D. S. et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models.
  arXiv:[2505.08762](https://arxiv.org/abs/2505.08762) (2025; preprint).
- GFN2-xTB: Bannwarth, C.; Ehlert, S.; Grimme, S. *J. Chem. Theory Comput.* **2019**, *15*,
  1652-1671. DOI [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176).
- ALPB: Ehlert, S.; Stahn, M.; Spicher, S.; Grimme, S. *J. Chem. Theory Comput.* **2021**, *17*,
  4250-4261. DOI [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471).
- Quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964. DOI
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
