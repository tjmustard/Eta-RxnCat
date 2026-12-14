# Tutorial: a charged reaction, the gas-phase identity S_N2

This tutorial runs Eta-RxnCat on a negatively charged system and compares the barrier with a
benchmark: the gas-phase identity S_N2 reaction

Cl⁻ + CH₃Cl → ClCH₃ + Cl⁻

at charge −1, multiplicity 1. The benchmark is Parthiban, S.; de Oliveira, G.; Martin, J. M. L.
*J. Phys. Chem. A* **2001**, *105*, 895-904, DOI
[`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000). It is a benchmark end-to-end case for
charged closed-shell support (v0.10.5), not a catalyst-family case study.

## What Eta supports with charge, and what it refuses

From v0.10.5 a plan may carry charged **closed-shell** species and transition states: any charge,
multiplicity 1. The charge is read from each template's state and passed to every engine; the
summary, the exports and the review bundle show it. What is not safe with a charge is refused when
the plan is bound, before anything runs, with a closed code:

| Code | When | Why |
|---|---|---|
| `open_shell_run_not_supported_v0105` | any node with multiplicity other than 1 | open shells stay refused (TJ's decision for v0.10.5); only closed shells are supported |
| `charged_run_not_supported_v070` | an enumerated candidate plan with a charged node | charged enumeration is not supported; the enumeration path is unchanged |
| `level_engine_neutral_only` | a charged node on a level whose engine is `mace` or `rdkit_ff` | those engines are neutral-only |
| `charged_ts_sampling_not_supported_v0105` | a charged transition state whose ensemble is sampled (not seeds-only) | the TS sampler builds bond orders with charge 0; a seeds-only charged TS is allowed |
| `charged_graph_sampling_not_supported_v0105` | a charged `identity: perceived_graph` species that is not seeds-only | openconf's perceived-graph builder never reads the charge (charged SMILES species keep their formal charges through openconf and ETKDG) |
| `graph_key_charge_conflict` | two nodes with one graph key and two charges | a graph key has no charge, so one key may not stand for two charge states |

One outcome is new as well: a TS template whose seed has a fragment with no usable anchor records
`seed:no_anchor`, and the next template is tried, as for a seed that cannot be embedded. Each refusal
is recorded in ADR-0102 (CANON); each waits for its own release to be lifted.

## The reaction and why two structures

In the gas phase this reaction has a double-well energy profile. The separated ions attract each other
and fall into an ion–dipole complex, Cl⁻···CH₃Cl. From the complex the system climbs to the
symmetric D₃ₕ transition state, where both C–Cl bonds are equal, and goes down to the mirror complex.
The barrier from the complex to the transition state is the **central barrier**; the paper prints it
as 13.61 kcal/mol at its W1′ and W2h levels (Table 4, Cl row: complexation energy 10.54, overall
barrier 3.07, central barrier 13.61).

| Id | Structure | Role |
|---|---|---|
| `cpx` | the ion–dipole complex Cl⁻···CH₃Cl, C₃ᵥ, `ClC.[Cl-]` | reactant |
| `ts` | the D₃ₕ transition state [Cl···CH₃···Cl]⁻, forms C1–Cl2 and breaks Cl0–C1 | transition state |

Atoms are numbered from 0 in RDKit's `AddHs` order of `ClC.[Cl-]`: Cl0 (the leaving group), C1, Cl2
(the nucleophile), H3, H4, H5. The case compares only these two structures: a lone `[Cl-]` cannot be
optimised (one atom), so the separated ions, the complexation energy and the overall barrier are not
part of it.

No coordinate comes from the paper. `seeds.py` in the case directory builds both seeds from a
recorded construction and writes them with the case's graph; `SOURCES.md` there records it.

## ΔE, not ΔH

Table 4 labels its columns ΔH, but the paper states that all its computed values are
"bottom-of-the-well", that is zero-point exclusive. So the number to compare is the electronic
barrier ΔE‡: the difference of the two structures' electronic energies, with no zero-point energy and
no thermal terms. The comparison reads each node's **E** (`energy: e`): the electronic energy of the
node's member with the lowest G. Each node here has one member.

## How Eta judges the transition state (G-E)

A transition state is accepted only if its one imaginary mode is the reaction. For a reaction that
forms one bond and breaks another, v0.10.5 adds G-E, an opt-in check that reads both bonds with their
signs: along the mode the forming bond must shorten and the breaking bond lengthen. The plan opts in
by declaring `breaking_bonds` and setting two values on the TS template: the signed overlap of the
mode with that two-bond motion (`min_forming_stretch_overlap: 0.85`) and each bond's own score
(`min_bond_motion_score: 0.70`); a score within the noise band of 0.02 counts as undetermined. P-RFO's
first step follows the same signed motion. These are TJ's marked values for this case. They were set
from the same saddle this case finds, so they guard against a regression and are not an independent
test: the independent test is the energy window below.

## Before you start

You need to run **from a source checkout**: the case data is not installed with the package. The run
needs the UMA weights and a CUDA GPU (`uv sync --extra gpu --extra mlip-uma --extra
opt-geometric`). From the repository root:

```sh
. .venv/bin/activate
export ETA_CASES="$PWD/tests/e2e/data/cases"
mkdir -p ~/eta-sn2-case
cd ~/eta-sn2-case
```

The blocks below are the ones the case's end-to-end test runs, word for word.

## 1. Check the case

`case check` reads the case offline: every file hash and formula, the printed value transcribed
twice, and the gate's rules and measured basis.

```sh eta-run
eta-rxncat case check "$ETA_CASES/sn2-cl-identity-parthiban2001/case.yaml"
```

Run it **before** `case compare`. `case compare` does not apply the gate rules again: it trusts that
`case check` passed.

## 2. Run the UMA plan

The plan optimises `cpx` and searches `ts` from its seed on UMA (`uma-s-1p2p1`) with P-RFO, both at
charge −1. It runs seeds only: no conformer search and no embedding.

```sh eta-run
eta-rxncat run "$ETA_CASES/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml" \
  --store sn2.sqlite --out run-uma
```

## 3. Summarise the run

```sh eta-run
eta-rxncat summary run-uma/scheduler_run.json \
  --plan "$ETA_CASES/sn2-cl-identity-parthiban2001/plans/uma.plan.yaml" --out summary-uma
```

Besides the free energies, the summary holds a `node_energies` table with each node's electronic
energy.

## 4. Compare with the benchmark

```sh eta-run
eta-rxncat case compare "$ETA_CASES/sn2-cl-identity-parthiban2001/case.yaml" \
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

case_dir = Path(os.environ["ETA_CASES"]) / "sn2-cl-identity-parthiban2001"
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

with ArtifactStore("sn2.sqlite") as store:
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

| Row | Quantity | Compared with (kcal/mol) | Gate |
|---|---|---|---|
| `K1` | UMA ΔE‡, `cpx` to `ts` | 13.61 | sign |
| `K2` | UMA ΔE‡, `cpx` to `ts` | 13.61 | window 10.61 to 16.61 |
| `K1g` | GFN2-xTB ΔE‡, `cpx` to `ts` | 13.61 | reported only |

Together `K1` and `K2` are TJ's rule for this case (2026-12-10): the barrier must be positive and
within 3.0 kcal/mol of 13.61. The window was fixed before Eta's value was known. Its basis,
`measurements/PMC1.json` in the case directory, is the pre-release measurement through Eta's own
engines: UMA 14.20 kcal/mol. A run outside the window is stopped and reported, never re-tuned.
GFN2-xTB is reported only; the pre-release value was 10.60.

Eta's electronic energies and the paper's come from very different methods: a machine-learned
potential (UMA) against W1′ and W2h, composite coupled-cluster methods. Read an `eta − literature`
difference as a difference between methods. Every node also has a free energy G, which is
quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)); no ΔG is compared with the paper.

The released run (v0.10.5, `tests/fixtures/v0.10.5/sn2-cl-identity-parthiban2001.uma/`) reads
UMA ΔE‡ = 14.202 kcal/mol, 0.592 above 13.61, so `K1` and `K2` pass (`comparison.csv`). Its `ts` has
one imaginary mode, −439.2 cm⁻¹, with both C–Cl at 2.3204 Å, and passes G-E: signed overlap 0.929,
per-bond scores 0.805 (`ts_review/ts_review.json`). TJ confirmed the transition state on the release's
review page (2026-12-10).

## The GFN2 plan

`plans/gfn2.plan.yaml` is the same case on GFN2-xTB in the gas phase. It is not part of this tutorial,
and its row `K1g` is reported only.

From v0.10.6 it gives a barrier: **GFN2-xTB ΔE‡ = 10.60 kcal/mol**, report only
(`tests/fixtures/v0.10.6/sn2-cl-identity-parthiban2001.gfn2/`). Its `ts` has one imaginary mode,
−432.0 cm⁻¹, with both C–Cl at 2.2111 Å, signed overlap 0.905 and per-bond scores 0.784
(`ts_review/ts_review.json`). TJ confirmed the transition state on the release's review page
(2026-12-14).

v0.10.5 refused this `ts` as `seed:face_undetermined`, so `K1g` read `missing`
(`tests/fixtures/v0.10.5/sn2-cl-identity-parthiban2001.gfn2/ts_review/ts_review.json`, kept as
history). That was a defect, not chemistry: at GFN2's saddle both C–Cl are under the 2.23 Å bond
cutoff, and the face check read the breaking partner as a collinear neighbour. The check now leaves a
declared breaking partner out.

## Limits of this case

- **Gas phase only.** In solution the profile is different; nothing here speaks to it.
- **One conformer per structure**, seeds only. For these two small, rigid structures that is the
  whole conformer space.
- **No separated ions.** The complexation energy and the overall barrier are not compared.
- **The transition state's C–Cl distances** (about 2.2–2.3 Å) sit near Eta's C–Cl bond cutoff, so the
  perceived bond graph of `ts` may list either bond or both; the identity check sets both declared
  pairs aside.

## References

- Parthiban, S.; de Oliveira, G.; Martin, J. M. L. Benchmark ab Initio Energy Profiles for the
  Gas-Phase SN2 Reactions Y⁻ + CH₃X → CH₃Y + X⁻ (X,Y = F,Cl,Br). Validation of Hybrid DFT Methods.
  *J. Phys. Chem. A* **2001**, *105*, 895-904. DOI
  [`10.1021/jp0031000`](https://doi.org/10.1021/jp0031000).
- UMA: Wood, B. et al. UMA: A Family of Universal Models for Atoms. *Adv. Neural Inf. Process.
  Syst.* **2025**, *38*, 143528-143564. DOI
  [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310).
- OMol25: Levine, D. S. et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models.
  arXiv:[2505.08762](https://arxiv.org/abs/2505.08762) (2025; preprint).
- GFN2-xTB: Bannwarth, C.; Ehlert, S.; Grimme, S. *J. Chem. Theory Comput.* **2019**, *15*,
  1652-1671. DOI [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176).
- Quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964. DOI
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
