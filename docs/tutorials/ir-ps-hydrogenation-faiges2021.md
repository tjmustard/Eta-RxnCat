# Tutorial: the step that sets the hand in an iridium-catalysed hydrogenation

This tutorial runs Eta-RxnCat on a cationic iridium system and compares one energy difference with a
value derived from the energies of a published DFT study: Faiges, J.; Borràs, C.; Pastor, I. M.;
Pàmies, O.; Besora, M.; Diéguez, M.
*Organometallics* **2021**, *40*, 3424–3435, DOI
[`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450).

The paper studies the hydrogenation of a trisubstituted olefin,
(E)-1-(but-2-en-2-yl)-4-methoxybenzene, by Ir catalysts with phosphorus, sulfur (P,S) ligands. The
step that sets the product's hand is the **migratory insertion**: one
hydride moves from Ir to a carbon of the bound olefin. The case holds four transition states of that
step, two for each of the ligands L1 and L2. Each is C56H65IrO4PS, 128 atoms, charge +1, singlet.

| Id | SI name | Product | In the plan |
|---|---|---|---|
| `L2_S` | TSL2/re+/MIA/SulfurR | S | yes |
| `L2_R` | TSL2/si-/MIA/SulfurR | R | yes |
| `L1_S` | TSL1/re-/MIB/SulfurS | S | yes |
| `L1_R` | TSL1/si+/MIB/SulfurS | R | yes, from a rule-made start: see [L1_R](#l1_r-a-start-made-by-a-rule) |

Three of the four start from the paper's geometry. `L1_R` starts from the paper's geometry with one
hydrogen moved by a fixed rule, because UMA has no reaction mode at the paper's geometry.

The structures and their energies are the paper's. The structures are not in this repository: see
[Obtaining the SI](#obtaining-the-si). `SOURCES.md` in the case directory gives the licence records
and says what is changed.

## What the comparison covers, and what it does not

The one gated value is **V1**: the ΔΔE‡ between the two transition states the paper names for ligand
L2, `L2_R` minus `L2_S`. A ΔΔE‡ is a difference of electronic energies.

- **It covers one ligand.** It does not test the ligand's effect.
- **It is not an ee.** Four transition states out of the many the paper computed per ligand cannot
  give one.
- **A pass is a regression check, not agreement with the paper.** The window, 2.4 to 4.6 kcal/mol, was
  set from Eta's own two UMA values (3.567 at the paper's geometries, 3.492 relaxed), with a margin of
  1.0. A pass shows that the code, the model and the settings still give these saddles, with `L2_S`
  below `L2_R` by about the same amount.

### What the paper reports, and what we derived

| ΔΔE‡ or ΔΔG‡, R − S, kcal/mol | L1 | L2 | Whose number |
|---|---|---|---|
| ΔΔG‡, the paper's final level (article Table 1, p. 3425) | 0.1 | 0.9 | Reported |
| The same level in the SI (SI Tables S4 and S6, second column) | 0.0 | 1.2 | Reported |
| ΔΔG‡, B3LYP-D3 (SI Tables S4 and S6, first column) | −1.7 | +3.2 | Reported |
| ΔΔE‡, B3LYP-D3, electronic | −1.226 (V2) | +4.248 (V1) | **Derived:** our subtraction of the SI geometry file's energies |
| ee, calculated (article Scheme 1, p. 3426; SI Tables S5 and S7) | 3% S | 70% S | Reported |
| ee, experiment (the same places) | 2% S | 63% S | Reported |

Positive means S is favoured.

- **The paper's final level** is PBE-D2/6-311G* single points on B3LYP-D3/6-31G* geometries, with
  quasi-harmonic free energies (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)) at 298.15 K. The SI's 0.0
  for L1 has a footnote: 0.01.
- **The free energies are read from the rows of the four transition states here** (the SI's tables
  list each one relative to the lowest): `L1_R` is TSL1/si+, `L1_S` TSL1/re−, `L2_R` TSL2/si−,
  `L2_S` TSL2/re+.
- **+4.248 and −1.226 are ours.** The paper prints neither. Its own final figure for the L2 pair is
  0.9, a free energy at another level.
- **0.9 lies outside V1's window.** The window is not a test of agreement with the paper's figure.

### The ligand effect is not a tested gate

The paper concludes S for both ligands, more strongly for L2. On UMA's electronic energies L1
favours R (V2 = −0.788) and L2 favours S (V1 = +3.492). The SI's electronic energies and the
paper's B3LYP-D3 free energies show the same signs; its final level and its experiment don't. So the
sign for L1 depends on the level.

V2 is the value for the Ir/L1 pair, and V3 = V1 − V2 is our number for how far the two ligands are
apart. **Measured on 12-13, before this plan existed. The shipped plan runs it again.**

| ΔΔE‡ (R − S), kcal/mol | Derived from the SI's electronic energies | UMA at the paper's geometry | UMA relaxed |
|---|---|---|---|
| V2 | −1.226 | −1.399 | −0.788 |
| V3 | +5.474 | +4.966 | +4.280 |

The shipped plan ran on 12-14 and gave the same three values: V1 = +3.492 (pass), V2 = −0.788 and
V3 = +4.280 (`tests/fixtures/v0.10.6/ir-ps-hydrogenation-faiges2021.uma/case_comparison.json`). TJ
confirmed all four transition states on the release's review page (2026-12-14).

Neither V2 nor V3 gates anything. Step 4 reports both beside V1.

## Obtaining the SI

The structures are in the paper's supporting information (SI) and are not redistributed here: two
records give the SI's coordinate file different licences (`SOURCES.md` of the case states both).
Neither the four structures nor the graph built from them are in this repository. They live in a
directory of your own, named by `ETA_RXNCAT_SI_DIR`, laid out as the case directory is. Every file
there is checked against the sha256 that the case's `si.sha256` pins, so a wrong or edited file is
refused by name.

Download the SI of the paper, DOI
[`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450), from the publisher:
the supplementary data that holds the structures' coordinates, as the zip or as the text file inside
it. Then, from the repository root, give it to the first command:

```sh
export ETA_RXNCAT_SI_DIR=~/eta-si
python3 tests/e2e/ir_si_to_xyz.py <SI file or zip> \
  "$ETA_RXNCAT_SI_DIR/ir-ps-hydrogenation-faiges2021/xyz"
uv run --no-sync python tests/e2e/build_case_graph.py \
  tests/e2e/data/cases/ir-ps-hydrogenation-faiges2021
```

The first writes the four structures, only if all four have their pinned sha256; it exits 2 for
another file. The second builds the graph from a committed skeleton (the graph without coordinates)
and your four files, only if its sha256 equals the pin. It also moves one atom of L1_R (H97, see
[L1_R](#l1_r-a-start-made-by-a-rule)). If you built the graph before L1_R was in the plan, run the
build command again: it replaces a file that doesn't match the pin.

Keep `ETA_RXNCAT_SI_DIR` exported in the shell that runs the blocks below. Without it, `case check`
and every run stop with an error that names the variable, the missing file and this case's
`SOURCES.md`, and the case's tests skip with the same reason.

## Before you start

You need to run **from a source checkout**: the case data is not installed with the package. The run
needs the UMA weights, a CUDA GPU (`uv sync --extra gpu --extra mlip-uma --extra opt-geometric`) and
the xtb 6.8.0 binary for the GFN2 single point (see the README; `ETA_RXNCAT_XTB`). From the
repository root:

```sh
. .venv/bin/activate
export ETA_CASES="$PWD/tests/e2e/data/cases"
mkdir -p ~/eta-ir-case
cd ~/eta-ir-case
```

The blocks below are the ones the case's tests run, word for word.

## 1. Check the case

`case check` reads the case offline: every file hash and formula, the energies transcribed twice, and
the gate's rules and measured basis.

```sh eta-run
eta-rxncat case check "$ETA_CASES/ir-ps-hydrogenation-faiges2021/case.yaml"
```

Run it **before** `case compare`. `case compare` does not apply the gate rules again: it trusts that
`case check` passed.

## 2. Run the UMA plan

The plan searches the four transition states `L2_S`, `L2_R`, `L1_S` and `L1_R` (the first three from
the paper's geometries, `L1_R` from its rule-made start) on UMA (`uma-s-1p2p1`) with P-RFO at its default settings, at charge +1. It runs seeds only: no
conformer search, no embedding and no reactants.

```sh eta-run
eta-rxncat run "$ETA_CASES/ir-ps-hydrogenation-faiges2021/plans/uma.plan.yaml" \
  --store ir.sqlite --out run-uma
```

Each transition state must have one imaginary mode that is the insertion. The check reads the two
bonds with their signs, so that along the mode the forming C–H shortens while the Ir–H lengthens
(signed overlap 0.45, and 0.40 for `L1_R`; a score of 0.15 for each bond). These values were set from
Eta's own modes on these structures: they guard against a regression and are not evidence for the
paper.

The plan also computes a **GFN2-xTB single point with ALPB dichloromethane** at each saddle. It is a
second, cheap energy for the summary. It is reported only and gates nothing.

## 3. Summarise the run

```sh eta-run
eta-rxncat summary run-uma/scheduler_run.json \
  --plan "$ETA_CASES/ir-ps-hydrogenation-faiges2021/plans/uma.plan.yaml" --out summary-uma
```

The summary holds a `node_energies` table with each node's electronic energy at each level, and each
node's free energy G. G is quasi-RRHO (Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964, DOI
[`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497)); its symmetry number is marked
provisional at this size, and no ΔG is compared with the paper.

## 4. Compare with the derived value

```sh eta-run
eta-rxncat case compare "$ETA_CASES/ir-ps-hydrogenation-faiges2021/case.yaml" \
  summary-uma/summary.json --out comparison
```

This writes `comparison/case_comparison.json` and `comparison/comparison.csv`, with three rows. It
exits 1 when the gated row fails. `V1` gates; `V2` and `V3` are reported and gate nothing.

| Row | Eta's ΔE‡ | Shown under "Literature value" | What the paper itself gives (article Table 1) |
|---|---|---|---|
| `V1` | `L2_S` to `L2_R`, window 2.4 to 4.6 | +4.248 | 0.9 |
| `V2` | `L1_S` to `L1_R` | −1.226 | 0.1, the **opposite sign** |
| `V3` | (`L2_R` + `L1_S`) − (`L2_S` + `L1_R`) | +5.474 | no counterpart |

**The column "Literature value" holds none of the paper's printed values here.** All three numbers
in it are derived by us from the SI's electronic energies. The paper's own final figures are free
energies at another level.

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

case_dir = Path(os.environ["ETA_CASES"]) / "ir-ps-hydrogenation-faiges2021"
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

with ArtifactStore("ir.sqlite") as store:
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

## L1_R: a start made by a rule

`L1_R` is the paper's R-leading transition state for ligand L1. It is the fourth transition state of
the plan. Its energies of 12-13, and V2 and V3, were **measured on 12-13, before this plan existed.
The shipped plan runs it again.** The whole record is `measurements/L1_R.json` in the case
directory.

**At the paper's geometry, eta does not start a search at its defaults.** UMA has no imaginary mode
there, and the best mode overlaps the reaction by only 0.347, below the 0.60 needed to pick it.

**Three searches.**

- **2026-12-12: failed.** A search from the paper's geometry, with a looser first pick (0.30) and up
  to 300 steps, lost the mode after 75 recorded frames. The highest frame was 218.2 kcal/mol above
  the start and the last was 139.0.
- **2026-12-13: passed, 14 of 14 items** of a rule written before the run. Eta made the start,
  because the paper's geometry has no reaction mode on UMA: the forming C–H was stretched from 1.25
  to 1.90 Å in steps of 0.05, out and back, with everything else relaxed, and the search started from
  the top of the outward sweep (C–H 1.40 Å, overlap 0.677). The hump there is about 0.8 kcal/mol,
  which is not a barrier height. The result: 8 steps, one imaginary mode at −244.2 cm⁻¹, bond scores
  0.478 (C–H) and 0.217 (Ir–H), 0.092 Å from the paper's geometry, the paper's face, and no spectator
  bond changed. The rule had looser limits than the first attempt's on two kinds of item (the three
  distance bands, and the gap to other modes), and three new checks; the saddle found also meets the
  first attempt's limits. A control on `L2_S`, run first, passed 9 of 9.
- **2026-12-14 (UTC): passed.** The start is the paper's geometry with one hydrogen moved by a rule:
  H97 goes along the line from C96 through H97 until C–H is 1.40 Å, where the scan had its top, and
  no other atom moves. At default settings it found the same saddle as 12-13 (0.00002 Å, 0.00005
  kcal/mol). **This start ships.**

**The shipped plan's run (12-14)** found it a third time, from the start that ships: one imaginary
mode at −244.2 cm⁻¹, signed overlap 0.4737, bond scores 0.478 (C–H) and 0.217 (Ir–H), 0.092 Å from
the paper's geometry, with the paper's face
(`tests/fixtures/v0.10.6/ir-ps-hydrogenation-faiges2021.uma/ts_review/ts_review.json`).

**How 0.40 was set.** The reaction mode's signed overlap at the saddle is 0.4738 (12-13) and 0.4737
(12-14). The rule (ADR-0110) takes the lowest counted measurement minus 0.05, rounded down to a
multiple of 0.05: 0.40. L1_R's mode is weaker than the others' (0.510 and up, checked at 0.45). An
Ir–H stretch at 1977 cm⁻¹ has 0.3938, within 0.08 of it; it is recorded and no longer limits the
value, because no rule requires a gap to the positive-frequency modes. On 2026-12-08 TJ decided to
judge a TS by its imaginary mode only: "only negative or imaginary frequencies are of importance here
positive ones are not". v0.10.6 takes that for the mode limits; the per-bond score and a global
cutoff come later.

**What wasn't counted.** Only a geometry with exactly one imaginary mode, at a saddle or the paper's
geometry, sets a value. Left out: the paper's geometry of `L1_R` (no imaginary mode), that of `L1_S`
(two), and twelve points of the scans, some of which score lower than 0.40. That definition was
written after their overlaps were known, and TJ kept it with the numbers shown.

**What this does not show.** The insertion mode is not clearly separate from the Ir–H stretch. Nobody
followed the path from the saddle to its two minima. The paper's own geometry does not pass the mode
check on UMA. The paper's transition state is a B3LYP-D3 one with a continuum solvent, so eta's
saddle is not a reproduction of it.

## What the plan cannot be changed to do

The molecule is charged and closed-shell, and two changes to the plan are refused when it is bound:

| Code | When |
|---|---|
| `charged_ts_sampling_not_supported_v0105` | a charged transition state whose ensemble is sampled, not seeds-only |
| `open_shell_run_not_supported_v0105` | any node with a multiplicity other than 1 |

## Limits of this case

- **No solvent in the UMA energies.** The paper optimises in dichloromethane; Eta's UMA values are
  gas phase.
- **One conformer of each structure,** from the paper.
- **Electronic energies only.** The paper's selectivities rest on free energies with further single
  points. Its final figures for these pairs are ΔΔG‡ = 0.9 kcal/mol (L2) and 0.1 (L1).
- **No reactants and no minima,** so no barrier heights.

## References

- Faiges, J.; Borràs, C.; Pastor, I. M.; Pàmies, O.; Besora, M.; Diéguez, M. Density Functional
  Theory-Inspired Design of Ir/P,S-Catalysts for Asymmetric Hydrogenation of Olefins.
  *Organometallics* **2021**, *40*, 3424–3435. DOI
  [`10.1021/acs.organomet.1c00450`](https://doi.org/10.1021/acs.organomet.1c00450).
- UMA: Wood, B. et al. UMA: A Family of Universal Models for Atoms. *Adv. Neural Inf. Process.
  Syst.* **2025**, *38*, 143528–143564. DOI
  [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310).
- OMol25: Levine, D. S. et al. The Open Molecules 2025 (OMol25) Dataset, Evaluations, and Models.
  arXiv:[2505.08762](https://arxiv.org/abs/2505.08762) (2025; preprint).
- GFN2-xTB: Bannwarth, C.; Ehlert, S.; Grimme, S. *J. Chem. Theory Comput.* **2019**, *15*,
  1652–1671. DOI [`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176).
- ALPB: Ehlert, S.; Stahn, M.; Spicher, S.; Grimme, S. *J. Chem. Theory Comput.* **2021**, *17*,
  4250–4261. DOI [`10.1021/acs.jctc.1c00471`](https://doi.org/10.1021/acs.jctc.1c00471).
- Quasi-RRHO free energies: Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955–9964. DOI
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).
