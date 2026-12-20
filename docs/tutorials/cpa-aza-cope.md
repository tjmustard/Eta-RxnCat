# Tutorial: the chiral phosphoric acid-catalysed 2-aza-Cope rearrangement

This tutorial runs Eta-RxnCat on one organocatalytic step and compares the result with the paper
that studied it: Falcone, B. N.; Grayson, M. N. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664,
DOI [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a).

## The reaction

A chiral phosphoric acid (CPA) protonates an *N*-homoallyl imine, and the iminium undergoes a
[3,3]-sigmatropic (2-aza-Cope) rearrangement through a chair-like transition state. The new
C-C bond decides the enantiomer of the product.

## Why one step and four structures

The rearrangement is the step that sets the selectivity, so the case models that step alone:

| Id | Structure | Role |
|---|---|---|
| `A-1` | imine-acid complex | reactant |
| `TS-1-major` | [3,3] transition state to the major enantiomer | transition state |
| `TS-1-minor` | [3,3] transition state to the minor enantiomer | transition state |
| `B-1` | product complex | product |

Each is the whole 123-atom complex, C63H52Br2NO4P, from the paper's supporting information. In
that atom order, numbered from 0, the forming bond is C5-C10 and the breaking bond C0-C1. A
complex of this size is run **seeds only**: no conformer search and no embedding, every structure
starting from its printed geometry. The case's files and where each is printed are listed in
`tests/e2e/data/cases/cpa-aza-cope-falcone2021/SOURCES.md`.

## Obtaining the SI

The four structures are printed in the paper's supporting information (SI). They are not in this
repository, and neither is the graph that is built from them. They live in a directory of your own,
named by `ETA_RXNCAT_SI_DIR`, laid out as the case directory is
(`cpa-aza-cope-falcone2021/xyz/A-1.xyz`, `cpa-aza-cope-falcone2021/graph/cpa.graph.yaml`). Every
file there is checked against the sha256 that
`tests/e2e/data/cases/cpa-aza-cope-falcone2021/si.sha256` pins, so a wrong or edited file is refused
by name.

1. Download the SI of Falcone and Grayson, *Org. Biomol. Chem.* **2021**, *19*, 3656-3664, DOI
   [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a), from the publisher.
2. Write the four structures as `xyz/A-1.xyz`, `xyz/TS-1-major.xyz`, `xyz/TS-1-minor.xyz` and
   `xyz/B-1.xyz` under `$ETA_RXNCAT_SI_DIR/cpa-aza-cope-falcone2021/`, keeping the SI's atom order.
   The transcription procedure (two independent extractions) is "Transcription" in
   `docs/case-studies/POLICY.md`. The sha256s are reached only with this exact layout:

   - line 1 is `123`;
   - line 2 is the file's title below, as written;
   - then 123 rows, each the element symbol and three numbers with six decimals, one space between
     them;
   - the file ends with a newline.

   | File | SI pages |
   |---|---|
   | `xyz/A-1.xyz` | S206-S208 |
   | `xyz/TS-1-major.xyz` | S74-S76 (the first TS-1-major record) |
   | `xyz/TS-1-minor.xyz` | S138-S141 (the first TS-1-minor record) |
   | `xyz/B-1.xyz` | S335-S337 |

   ```text
   A-1 - Falcone & Grayson OBC 2021 SI p.S206-S208 - M06-2X/6-31G* E = -8271.56668124 G = -8270.684820 Hartree
   TS-1-major - Falcone & Grayson OBC 2021 SI p.S74-S76 - M06-2X/6-31G* E = -8271.53713845 G = -8270.650848 Hartree
   TS-1-minor - Falcone & Grayson OBC 2021 SI p.S138-S141 - M06-2X/6-31G* E = -8271.53796019 G = -8270.651163 Hartree
   B-1 - Falcone & Grayson OBC 2021 SI p.S335-S337 - M06-2X/6-31G* E = -8271.58987569 G = -8270.703401 Hartree
   ```

3. Check the four files against the pins (the graph is listed too, and does not exist until step 4):

   ```sh
   export ETA_RXNCAT_SI_DIR=~/eta-si
   (cd "$ETA_RXNCAT_SI_DIR/cpa-aza-cope-falcone2021" &&
     sha256sum -c --ignore-missing "$OLDPWD/tests/e2e/data/cases/cpa-aza-cope-falcone2021/si.sha256")
   ```

4. Build the graph once. It is filled from a committed skeleton (the graph without coordinates)
   and your four files, and it is written only if its sha256 equals the pin:

   ```sh
   uv run --no-sync python tests/e2e/build_case_graph.py tests/e2e/data/cases/cpa-aza-cope-falcone2021
   ```

5. Keep `ETA_RXNCAT_SI_DIR` exported in the shell that runs the blocks below. Without it, `case
   check` and every run stop with an error that names the variable, the missing file and this case's
   `SOURCES.md`, and the case's tests that need a structure skip with the same reason.

## Before you start

You need to run **from a source checkout**: the case data is not installed with the package. The
run needs the UMA weights and a CUDA GPU (`uv sync --extra gpu --extra mlip-uma --extra
opt-geometric`) and the xtb 6.8.0 binary (on `PATH`, or named by `ETA_RXNCAT_XTB`). From the
repository root:

```sh
. .venv/bin/activate
export ETA_CASES="$PWD/tests/e2e/data/cases"
mkdir -p ~/eta-cpa-case
cd ~/eta-cpa-case
```

The blocks below are the ones the case's end-to-end test runs, word for word.

## 1. Check the case

`case check` reads the case offline: every file hash and formula, every printed value transcribed
twice, every derived value recomputed, and every gate's rules and measured basis.

```sh eta-run
eta-rxncat case check "$ETA_CASES/cpa-aza-cope-falcone2021/case.yaml"
```

Run it **before** `case compare`. `case compare` does not apply the gate rules again: it trusts
that `case check` passed, so a manifest that breaks them would otherwise be compared as if it
were sound.

## 2. Run the UMA plan

The plan optimises the two minima, searches both transition states from their printed geometries
on UMA (`uma-s-1p2p1`), and adds a GFN2-xTB single point with the ALPB model for toluene on each
structure.

```sh eta-run
eta-rxncat run "$ETA_CASES/cpa-aza-cope-falcone2021/plans/uma.plan.yaml" \
  --store cpa.sqlite --out run-uma
```

The C-C forming window of each transition state is widened to [1.55, 2.55] angstrom in this plan
only: the printed transition states have C5-C10 distances near 1.8 angstrom, below the default
[1.90, 2.90].

## 3. Summarise the run

```sh eta-run
eta-rxncat summary run-uma/scheduler_run.json \
  --plan "$ETA_CASES/cpa-aza-cope-falcone2021/plans/uma.plan.yaml" --out summary-uma
```

## 4. Compare with the paper

```sh eta-run
eta-rxncat case compare "$ETA_CASES/cpa-aza-cope-falcone2021/case.yaml" \
  summary-uma/summary.json --out comparison
```

This writes `comparison/case_comparison.json` and `comparison/comparison.csv`. It exits 1 when a
gated row fails. The rows of the GFN2 plan read `missing` here, because that plan is not run.

## 5. Build the review bundle

The review bundle is an offline HTML folder. This step adds the comparison to it as the "Case
study" section.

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

case_dir = Path(os.environ["ETA_CASES"]) / "cpa-aza-cope-falcone2021"
spec = load_case(case_dir / "case.yaml")
plan = load_run_plan(case_dir / "plans" / "uma.plan.yaml")
run = SchedulerRun.model_validate_json(Path("run-uma/scheduler_run.json").read_bytes())
comparison = json.loads(Path("comparison/case_comparison.json").read_bytes())


def nodes_read(item):
    """The network nodes a comparison reads, for the rows of this run's plan."""
    selector = item.selector
    if item.plan != "uma":
        return []
    if selector.kind == "node_difference":
        return [*selector.from_node_ids, *selector.to_node_ids]
    if selector.kind == "selectivity":
        return [binding.node_id for binding in plan.ts]
    return []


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

with ArtifactStore("cpa.sqlite") as store:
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

Open `bundle/index.html`. The output directory of a bundle must be new or empty.

## Reading the comparison

Eta's ΔG, ΔG‡ and ΔΔG‡ below are quasi-RRHO free energies (Grimme, S. *Chem. Eur. J.* **2012**,
*18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)); the
literature values follow the paper's own method, as the next paragraph states.

The paper's geometries and thermal corrections are M06-2X/6-31G* in the gas phase, with
M06-2X/def2-TZVPP and SMD single points. Eta computes none of those: a UMA value and a literature
value differ in method, so read the `eta − literature` difference as a difference between
methods, not as an error of either.

### The two window rows

| Row | Quantity | Literature (kcal/mol) | Window on eta's value (kcal/mol) |
|---|---|---|---|
| `K1` | ΔG‡, `A-1` to `TS-1-major` | 22.011, derived (SMD dibutyl ether) | [21.9, 28.4] |
| `K2` | ΔG, `A-1` to `B-1` | -11.029, derived (SMD dibutyl ether) | [-10.7, -5.2] |

A window is **UMA reproducibility at the paper's structures**: it was measured from eta's own
pre-build UMA runs (for `K1`, 23.42 at the printed geometries and 26.86 after optimisation) with a
1.5 kcal/mol margin. Passing it says that eta reproduces itself; it does not say that eta agrees
with the paper. The page and the CSV show the literature delta beside it.

A row gates only when the person has confirmed its literature value. Until then `case compare`
reports it with the code `unconfirmed_not_gated`.

### A known mismatch in the paper

The article prints a barrier of 21.9 kcal/mol. Its own printed energies give 22.01 kcal/mol, so
the printed 21.9 is recorded as a known mismatch and never gates; `K1` compares with the derived
22.011.

### Selectivity is reported, not gated

The paper's ΔΔG‡ (minor minus major) is 1.26 kcal/mol in dibutyl ether and 1.21 in toluene, and
its experiment gives an enantiomer ratio of 97:3. The gas-phase sign differs: from the printed
M06-2X/6-31G* gas energies ΔΔG‡ is -0.20 kcal/mol at these structures. In the supporting
information, the gas-lowest TS-1 conformers also favour the minor transition state, a pointer that
no row compares. UMA at the printed geometries gave +2.64 kcal/mol, favouring the major transition
state. A gas-phase UMA sign therefore tests nothing that the paper settles, and the row is
reported.

### Electronic barriers

`summary.json` holds free energies only, so the electronic barriers are not compared. For
reference: eta's pre-build UMA run at the printed geometries gave ΔE‡ = 21.82 kcal/mol, and the
printed M06-2X/6-31G* gas energies give 18.54 kcal/mol.

### The GFN2 plan

`plans/gfn2.plan.yaml` is not part of this tutorial. Its rows are reported only. In the v0.10.1
run neither of its transition-state searches converged: both ended
`seed:ts_search_failed:no_reaction_mode` (see the CHANGELOG's Known issues).

## Ensemble (v0.10.4)

`plans/uma.ens.plan.yaml` is the tutorial plan with a CREST conformer ensemble on every transition
state. It is not run by this tutorial; its rows (`K1e` and the others ending in `e`) copy the
shipped rows' literature value, selector and gate, and read `missing` here.

- **Sampler.** CREST 3.0.2 with GFN-FF (`sampler: crest`, `crest_method: gfnff`; Pracht, P. et al. *J. Chem. Phys.* **2024**, *160*, 114110, DOI [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665-15673, DOI [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239)).
- **Frozen set.** `[0, 1, 2, 5, 7, 10, 11, 13, 14, 31]`, eta's own set (no hydrogen is added to it).
- **Window.** `crest_energy_window_kcal_mol: 8.7`, passed to CREST as `-ewin`: the largest GFN-FF to UMA re-ranking measured (6.72 kcal/mol) plus 2.0, TJ's value. It selects starts; it is never a weight, and the free energies stay UMA's, quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).
- **Drift ceiling.** A CREST start whose frozen atoms moved more than 0.50 angstrom is refused as `frozen_drift`, before the bond check.
- **`max_research`.** 10, as before.
- **Minima.** The minima `A-1` and `B-1` stay **seeds-only**: openconf placed the two fragments of each minimum on top of each other, so every sampled member lost the SI graph's heavy-atom bonds (`heavy_bonds_differ`) and none could be kept. The ensemble therefore samples the transition states only.
- **openconf.** Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper.

The review page shows, for each transition state, how many conformers CREST gave, how many starts were refused and why, the members kept, the window, each start's drift and CREST energy, and the flags that mark a thin ensemble.

| Row | Shipped (v0.10.1) | v0.10.4 re-run | Ensemble |
|---|---|---|---|
| K1 / K1e (ΔG‡, A-1 to TS-1-major) | 27.2681 | 27.2713 | 26.5106 |
| K2 / K2e (ΔG_r, B-1 minus A-1) | -6.3846 | -6.3844 | -6.3861 |

Values are in kcal/mol. "Shipped" is the v0.10.1 release record, "re-run" is v0.10.4's seeds-only
run of the same plan (`docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.cpa-aza-cope-falcone2021.json`,
`engines.uma.rows.<id>.eta_value_kcal_mol`) and "ensemble" is the `eta_value_kcal_mol` of the `..e`
row in `tests/fixtures/v0.10.4/cpa-aza-cope-falcone2021.uma-ens/comparison.csv`. Both ensemble rows
gate a window ([21.9, 28.4] and [-10.7, -5.2]) and pass. Every ΔG is quasi-RRHO (Grimme, *Chem. Eur.
J.* **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

What moved:

- **K1e** fell by 0.76 against the shipped value (27.27 to 26.51): `TS-1-major` kept four members
  within 0.36 kcal/mol of one another, which lowers its free energy by about RT ln 4.
- **K2e** did not move (-6.3846 to -6.3861): `A-1` and `B-1` stay one member each, since openconf
  placed the two fragments of each minimum on top of each other.
- **The enantiomeric excess**, which no row gates, is reported in the summary: **28.5 % favouring
  the major pathway** from the ensemble (ΔΔG‡ +0.347 kcal/mol), against 94.2 % seeds-only (the
  v0.10.1 fixture, +2.082). The ensemble value is far below the seeds-only value because major has
  four near-degenerate members and minor is dominated by one member, `crest:7`, 2.40 kcal/mol below
  minor's seed (weight 0.857). An earlier ensemble run gave 33.7 % favouring *minor*; it is
  withdrawn, because major then had a single member: all ten of its re-searches failed
  (`no_reaction_mode`) until ADR-0101's rule let a re-search follow the start's single negative
  Hessian mode (CPA only; interim until v0.11.0).

Coverage, from the run records (`scheduler_run.json`, `ts_units[*].ensemble`):

| TS | CREST conformers | distinct starts | searched (`max_research`) | members kept | `lowest_is_seed_bool` | saturated |
|---|---|---|---|---|---|---|
| TS-1-major | 68 | 16 | 10 | 4 | false | yes: 10 of 16 starts searched |
| TS-1-minor | 414 | 119 | 10 | 5 | false | yes: 10 of 119 starts searched |

`max_research` defaults to 10 (`TSEnsembleOptions`, `src/eta_rxncat/mapping/enumerator.py`) and a
plan can set it; the starts after the tenth in CREST's order were not searched.

**Window and gap.** The pre-optimisation window is 8.7 kcal/mol = 6.72 (the largest GFN-FF to UMA
re-ranking measured) + 2.0. The largest re-ranking over this case's kept members is 3.34 kcal/mol
(`TS-1-minor` 3.34, `TS-1-major` 0.23; `docs/prd/v0.10.4/measurements/window_gap.json`).

TJ confirmed all nine members (`TS-1-major` 4, `TS-1-minor` 5) on the Phase 3 page of 2026-12-09.

## References

- Falcone, B. N.; Grayson, M. N. Understanding the mechanism of the chiral phosphoric
  acid-catalyzed aza-Cope rearrangement. *Org. Biomol. Chem.* **2021**, *19*, 3656-3664. DOI
  [`10.1039/d0ob02458a`](https://doi.org/10.1039/d0ob02458a).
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
