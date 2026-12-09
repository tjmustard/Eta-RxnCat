# Tutorial: the NHC-catalysed Michael addition of a homoenolate to an aminochalcone

This tutorial runs Eta-RxnCat on one N-heterocyclic-carbene (NHC) step and compares the result with
the paper that studied it: Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*,
8437-8446, DOI [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769). The reaction
it computes was reported experimentally by Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R.
*Angew. Chem. Int. Ed.* **2014**, *53*, 6506-6510, DOI
[`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620).

## The reaction

The NHC catalyst and an aliphatic ester give a homoenolate (`M4`, a neutral dienol in this
structure). It adds to an *N*-tosyl-2-aminochalcone (`R2`) in a Michael addition that forms a new
C-C bond and decides the configuration of the product.

## Why one step and four structures

The C-C bond formation is the step that sets the stereochemistry, so the case models that step
alone, with the two competing transition states the case compares:

| Id | Structure | Role |
|---|---|---|
| `M4` | homoenolate, 58 atoms, C25H29N3O | reactant |
| `R2` | aminochalcone, 46 atoms, C22H19NO3S | reactant |
| `TS5RR` | transition state to the (R,R) product, 104 atoms | transition state |
| `TS5SS` | transition state to the (S,S) product, 104 atoms | transition state |

A transition state lists `M4`'s 58 atoms first, then `R2`'s 46. In that order, numbered from 0, the
forming bond is C3-C71 and the active atoms are C3, O69, C71, N85 and H86. A complex of this size
is run **seeds only**: no conformer search and no embedding, every structure starting from its
printed geometry. The two other stereoisomeric transition states of the paper are not part of the
case. The case's files and where each is printed are listed in
`tests/e2e/data/cases/nhc-michael-wang2020/SOURCES.md`.

## Obtaining the SI

The four structures are printed in the paper's supporting information (SI). The SI is available
from the publisher for research use and is not redistributed here: neither the four structures nor
the graph that is built from them are in this repository. They live in a directory of your own,
named by `ETA_RXNCAT_SI_DIR`, laid out as the case directory is (`nhc-michael-wang2020/xyz/M4.xyz`,
`nhc-michael-wang2020/graph/nhc.graph.yaml`). Every file there is checked against the sha256 that
`tests/e2e/data/cases/nhc-michael-wang2020/si.sha256` pins, so a wrong or edited file is refused by
name.

1. Download the SI of Wang, Qu, Wei and Lan, *J. Org. Chem.* **2020**, *85*, 8437-8446, DOI
   [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769), from the publisher.
2. Write the four structures as `xyz/M4.xyz`, `xyz/R2.xyz`, `xyz/TS5RR.xyz` and `xyz/TS5SS.xyz`
   under `$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020/`. The SI pages that print each one are in
   `SOURCES.md`, and the transcription procedure (the file format, two independent extractions)
   is "Transcription" in `docs/case-studies/POLICY.md`. Each file's sha256 is in `si.sha256`.
3. Check the four files against the pins (the graph is listed too, and does not exist until step 4):

   ```sh
   export ETA_RXNCAT_SI_DIR=~/eta-si
   (cd "$ETA_RXNCAT_SI_DIR/nhc-michael-wang2020" &&
     sha256sum -c --ignore-missing "$OLDPWD/tests/e2e/data/cases/nhc-michael-wang2020/si.sha256")
   ```

4. Build the graph once. It is filled from a committed skeleton (the graph without coordinates)
   and your four files, and it is written only if its sha256 equals the pin:

   ```sh
   uv run --no-sync python tests/e2e/build_case_graph.py tests/e2e/data/cases/nhc-michael-wang2020
   ```

5. Keep `ETA_RXNCAT_SI_DIR` exported in the shell that runs the blocks below. Without it, `case
   check` and every run stop with an error that names the variable, the missing file and this case's
   `SOURCES.md`, and the case's tests skip with the same reason.

## Before you start

You need to run **from a source checkout**: the case data is not installed with the package. The
run needs the UMA weights and a CUDA GPU (`uv sync --extra gpu --extra mlip-uma --extra
opt-geometric`) and the xtb 6.8.0 binary (on `PATH`, or named by `ETA_RXNCAT_XTB`). From the
repository root:

```sh
. .venv/bin/activate
export ETA_CASES="$PWD/tests/e2e/data/cases"
mkdir -p ~/eta-nhc-case
cd ~/eta-nhc-case
```

The blocks below are the ones the case's end-to-end test runs, word for word.

## 1. Check the case

`case check` reads the case offline: every file hash and formula, every printed value transcribed
twice, every derived value recomputed, and every gate's rules and measured basis.

```sh eta-run
eta-rxncat case check "$ETA_CASES/nhc-michael-wang2020/case.yaml"
```

Run it **before** `case compare`. `case compare` does not apply the gate rules again: it trusts
that `case check` passed.

## 2. Run the UMA plan

The plan optimises the two reactants, searches both transition states from their printed geometries
on UMA (`uma-s-1p2p1`), and adds a GFN2-xTB single point with the ALPB model for toluene on each
structure.

```sh eta-run
eta-rxncat run "$ETA_CASES/nhc-michael-wang2020/plans/uma.gate.plan.yaml" \
  --store nhc.sqlite --out run-uma
```

Each transition state is measured against the two separate reactants `M4` and `R2`.

The plan is `uma.gate.plan.yaml`, the v0.10.2 plan plus one declaration, `allowed_h_moves: [[86, 69, 85]]`
on both transition states. The structure identity rule (v0.10.4) refuses an optimised structure
whose hydrogens sit on different atoms than in the paper's. In TS5RR the acidic proton H86 sits
between the oxygen O69 and the nitrogen N85 of the SI structure (1.089 Å from O69, 1.382 Å from N85),
and the optimised structure may hold it on either. The declaration says that move is the same
structure, and it names only those three atoms. TJ reviewed the transfer: "This is a acidic proton
transfer. It's kind of being stabilized by both the nitrogen and the oxygen. I don't think this
transfer changes anything." (Q-S3, 2026-12-05), and he approved declarable moves with tight limits
(Q-I1 A). The plan the v0.10.2 record used, `plans/uma.plan.yaml`, is kept unchanged as the case's
`superseded` plan, so that record still ties to a file in the tree. The structures and the
reference values are those of Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*,
8437-8446, DOI [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769); the reaction
is that of Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**,
*53*, 6506-6510, DOI [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620).

## 3. Summarise the run

```sh eta-run
eta-rxncat summary run-uma/scheduler_run.json \
  --plan "$ETA_CASES/nhc-michael-wang2020/plans/uma.gate.plan.yaml" --out summary-uma
```

## 4. Compare with the paper

```sh eta-run
eta-rxncat case compare "$ETA_CASES/nhc-michael-wang2020/case.yaml" \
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

case_dir = Path(os.environ["ETA_CASES"]) / "nhc-michael-wang2020"
spec = load_case(case_dir / "case.yaml")
plan = load_run_plan(case_dir / "plans" / "uma.gate.plan.yaml")
run = SchedulerRun.model_validate_json(Path("run-uma/scheduler_run.json").read_bytes())
comparison = json.loads(Path("comparison/case_comparison.json").read_bytes())


def nodes_read(item):
    """The network nodes a comparison reads, for the rows of this run's plan."""
    selector = item.selector
    if item.plan != "uma-gate":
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

with ArtifactStore("nhc.sqlite") as store:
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

Every ΔG, ΔG‡ and ΔΔG‡ of Eta-RxnCat on this page is a quasi-RRHO free energy (Grimme, S.
*Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)). The paper's values follow the
paper's own method, below. ΔΔG‡ is always TS5SS minus TS5RR, so a positive value favours RR.

### The paper's two levels, and what Eta computes

The paper optimises at M06-2X/6-31G(d,p) with the IEF-PCM model for toluene (its level L1), and
prints its barriers from M06-2X-D3/6-311++G(2df,2pd) single points on those geometries, also in
PCM toluene (its level L2). Eta computes neither. Its UMA values are **gas phase**, with no implicit
solvent, at a 1 M standard state.

- Printed barriers at level L2//L1: ΔG‡ 6.9 (TS5RR) and 11.5 (TS5SS) kcal/mol. The article states
  ΔΔG‡ = 4.6 kcal/mol.
- Derived here from the SI's printed free energies at level L1 (PCM toluene, at the SI's TS5RR and
  TS5SS conformers): ΔΔG‡ = 5.34 kcal/mol; ΔG‡ from `M4` + `R2` to TS5RR = 7.18 kcal/mol at 1 atm,
  which is 5.29 kcal/mol at 1 M. These free energies are the paper's, so they carry its thermal
  corrections. The SI prints no temperature or pressure for them: 298.15 K and 1 atm are
  Gaussian 09 defaults, **assumed, not printed**.

Compare Eta's 1 M barrier only with the 1 M value, not with the 1 atm one. A level L1 or L2 value in
PCM toluene and a UMA gas value differ in method and in medium, so read an `eta − literature`
difference as a difference between methods.

### A known mismatch in the supporting information

The SI states 6.9 and 11.5 and then uses 4.4 (18480 J/mol); 11.5 − 6.9 = 4.6; the SI does not say
where 4.4 comes from. The printed 4.4 is recorded as a known mismatch and never gates.

### The proton, and why only the sign gates

At the paper's TS5RR geometry, H86 sits on O69 (O69-H86 1.089, N85-H86 1.382 angstrom); at TS5SS it
sits on N85 (N85-H86 1.033 angstrom). Eta's own pre-build optimisation of both transition states was
run by the standalone P-RFO (precompute runner, eta `e946532`). In it H86 moved to N85 in TS5RR too
(O69-H86 1.693, N85-H86 1.039 angstrom) and stayed on N85 in TS5SS (1.035 angstrom), so Eta's pair
differs in protonation from the paper's PCM pair.

- Relaxing from the printed geometry lowered the UMA energy of TS5RR by 8.91 kcal/mol and of TS5SS
  by 4.44 kcal/mol.
- At the printed geometries, before any optimisation, UMA gave ΔΔE‡ = -1.06 kcal/mol and
  ΔΔG‡ = +0.49 kcal/mol. These are not stationary points of the UMA surface (largest forces 0.020
  and 0.021 Eh/bohr for TS5RR and TS5SS), so their thermal corrections are only indicative.
- After optimisation UMA gave ΔΔG‡ = +3.55 kcal/mol.

The one gated row, `K1`, is the **UMA gas-phase ordering of the relaxed TS pair (H86 on N85 in
both)**: it must be positive, the sign of the 5.34 kcal/mol derived from the SI. It is a sign gate
with no window, because the value at the printed geometries is within 1 kcal/mol of zero. It
checks an ordering of Eta's two structures, which are not protonated as the paper's pair is, so a
pass says nothing about the paper's own sign. A row gates only when the person has confirmed its
literature value; until then `case compare` reports it with the code `unconfirmed_not_gated`.

### The other rows

| Row | Quantity | Compared with (kcal/mol) |
|---|---|---|
| `K3` | UMA ΔG‡ (1 M), `M4` + `R2` to TS5RR | 5.29, derived, 1 M |
| `K4` | ΔΔG‡, TS5SS minus TS5RR: GFN2-xTB ALPB(toluene) single-point energy plus UMA's quasi-RRHO free-energy correction (Grimme 2012), on the UMA structures | 5.34, derived ΔΔG‡ |

Both are reported only. For the electronic energies the paper's SI gives, by derivation, ΔE‡ =
-11.89 kcal/mol (`M4` + `R2` to TS5RR) and ΔΔE‡ = 4.35 kcal/mol; UMA at the printed geometries gave
-9.46 and -1.06 kcal/mol. `summary.json` holds free energies only, so these are not compared rows.

### The experiment

The experiment gives 94% ee. At 298.15 K that corresponds to a free energy difference of about
2.1 kcal/mol, while the computed ΔΔG‡ from the paper are 4.6 (level L2) to 5.3 (level L1) kcal/mol.
The computed and measured selectivities therefore differ by more than 2 kcal/mol, and nothing here
gates on the experiment.

### Limits of this case

- Four structures and one conformer each: the SI's own conformer table lists, for both RR and SS,
  another conformer 0.7 kcal/mol above the one used.
- The symmetry number of each transition state is provisional: they have more than 100000 graph
  automorphisms, so σ = 1 is recorded (a provisional G).

### The GFN2 plan

`plans/gfn2.plan.yaml` is not part of this tutorial. Its rows are reported only. They were
expected to read `missing`, and the v0.10.2 release's run
([record](../prd/v0.10.2/ACCEPTANCE_RESULT.json)) gave:

- TS5RR **converged**, with one imaginary mode at -109.03 cm⁻¹ and H86 on O69, the paper's
  protonation (UMA's relaxed pair holds H86 on N85);
- TS5SS is `missing`: its search ended `seed:ts_search_failed:max_steps`;
- `K1g`, the GFN2 ΔΔG‡, is therefore `missing`;
- `K3g`, the GFN2 ΔG‡ from `M4` + `R2` to TS5RR, is -1.90 kcal/mol (quasi-RRHO, Grimme 2012),
  reported.

## Ensemble (v0.10.4)

`plans/uma.ens.plan.yaml` is the tutorial plan with a CREST conformer ensemble on every transition
state. It is not run by this tutorial; its rows (`K1e` and the others ending in `e`) copy the
shipped rows' literature value, selector and gate, and read `missing` here.

- **Sampler.** CREST 3.0.2 with GFN-FF (`sampler: crest`, `crest_method: gfnff`; Pracht, P. et al. *J. Chem. Phys.* **2024**, *160*, 114110, DOI [`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592); Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665-15673, DOI [`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239)).
- **Frozen set.** `[2, 3, 5, 69, 70, 71, 73, 85, 86]`, eta's own set (no hydrogen is added to it).
- **Window.** `crest_energy_window_kcal_mol: 8.7`, passed to CREST as `-ewin`: the largest GFN-FF to UMA re-ranking measured (6.72 kcal/mol) plus 2.0, TJ's value. It selects starts; it is never a weight, and the free energies stay UMA's, quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).
- **Drift ceiling.** A CREST start whose frozen atoms moved more than 0.50 angstrom is refused as `frozen_drift`, before the bond check.
- **`max_research`.** 10, as before.
- **Minima.** `M4` and `R2` are sampled by openconf (resolve found 24 and 12 samples, all with the SI graph's chemistry).
- **openconf.** Wagen, C. *openconf* (Rowan), version 0.0.21, <https://github.com/rowansci/openconf>, commit `fdc1af5`, MIT; software, no paper.

The ensemble probes the rotors outside the frozen core. It does not probe the proton site: the proton H86 that `allowed_h_moves` declares is frozen with the core, so the ensemble cannot move it.

The review page shows, for each transition state, how many conformers CREST gave, how many starts were refused and why, the members kept, the window, each start's drift and CREST energy, and the flags that mark a thin ensemble.

| Row | Shipped (v0.10.2) | v0.10.4 re-run | Ensemble |
|---|---|---|---|
| K1 / K1e (ΔΔG‡, TS5SS minus TS5RR) | 3.4759 | 3.5538 | 3.5865 |

Values are in kcal/mol, and only numbers are given: this case's coordinates stay out of the
repository. "Shipped" is the v0.10.2 release record, "re-run" is v0.10.4's run of the tutorial plan
`plans/uma.gate.plan.yaml` (identity record `docs/prd/v0.10.4/identity/ACCEPTANCE_RESULT.nhc-michael-wang2020.json`,
`engines.uma.rows.K1.eta_value_kcal_mol`) and "ensemble" is the `eta_value_kcal_mol` of row `K1e` in
`tests/fixtures/v0.10.4/nhc-michael-wang2020.uma-ens/comparison.csv`. K1e gates the sign, as K1 does,
and passes. Every ΔG is quasi-RRHO (Grimme, *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)).

What moved: K1e is 0.11 above the shipped value and 0.03 above the re-run. The ensemble gave no
transition-state benefit here: both pathways kept **one** member at the gate level (`crest:10` for
TS5RR, `crest:40` for TS5SS; `lowest_is_seed_bool` is false for both), so K1e carries the seed's own
value. The ten searched starts of each pathway all relaxed onto the seed's basin and were merged
(merge RMSDs about 0.0016 and 7 x 10⁻⁶ angstrom). Whether that is a finding about this case or about the
search cap is open (RT-10, TJ's open item).

Coverage, from the run record (`scheduler_run.json`, `ts_units[*].ensemble`):

| TS | CREST conformers | distinct starts | searched (`max_research`) | refused starts | members kept | saturated |
|---|---|---|---|---|---|---|
| TS5RR | 524 | 136 | 10 | `frozen_drift` 45 | 1 | yes: 10 of 136 starts searched |
| TS5SS | 361 | 56 | 10 | `frozen_drift` 130 | 1 | yes: 10 of 56 starts searched |

The minima are sampled by openconf: `M4` from a pool of 25 to 5 members and `R2` from 13 to 3 (one
dropped). `max_research` defaults to 10 (`TSEnsembleOptions`, `src/eta_rxncat/mapping/enumerator.py`)
and a plan can set it.

**Window and gap.** The pre-optimisation window is 8.7 kcal/mol = 6.72 (the largest GFN-FF to UMA
re-ranking measured) + 2.0. The re-ranking of the kept members is 4.77 kcal/mol for TS5RR and 4.62 for
TS5SS (`docs/prd/v0.10.4/measurements/window_gap.json`), inside the window.

TJ confirmed both members (TS5RR, TS5SS) on the Phase 3 page of 2026-12-09.

## References

- Wang, Y.; Qu, L.-B.; Wei, D.; Lan, Y. *J. Org. Chem.* **2020**, *85*, 8437-8446. DOI
  [`10.1021/acs.joc.0c00769`](https://doi.org/10.1021/acs.joc.0c00769).
- Fu, Z.; Jiang, K.; Zhu, T.; Torres, J.; Chi, Y. R. *Angew. Chem. Int. Ed.* **2014**, *53*,
  6506-6510. DOI [`10.1002/anie.201402620`](https://doi.org/10.1002/anie.201402620).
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
