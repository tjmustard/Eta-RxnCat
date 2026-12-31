# Conformers with openconf (and CREST for transition states)

Since v0.10.0 eta searches conformers with [openconf](https://github.com/rowansci/openconf) by
default, for minima and for transition-state (TS) ensembles. This tutorial shows the default, the
older ETKDG path, frozen atoms, a metal complex, a copper transition state and the opt-in CREST
sampler.

Blocks that run on GFN2-xTB are executed verbatim, in order, by
`tests/e2e/test_tutorial_openconf.py`. Blocks that need UMA are marked **not run by the tutorial
E2E** and quote a recorded result instead.

Free energies in eta, and every ΔG, ΔG‡ and ΔΔG‡ below, are quasi-RRHO: Grimme, S. *Chem. Eur. J.*
**2012**, *18*, 9955–9964, DOI [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497).

## Setup

You need Python 3.12 or 3.13, the `opt-geometric` extra and the xtb 6.8.0 binary:

```bash
uv sync --extra opt-geometric
export ETA_RXNCAT_XTB=/path/to/xtb
```

Run the commands from the repository root. They write into `work/`.

## 1. The default: openconf

openconf is software with no paper: Wagen, C. *openconf* (Rowan), version 0.0.21, commit
`fdc1af5`, MIT. Its torsion rules come from Guba, W.; Meyder, A.; Rarey, M.; Hert, J. *J. Chem.
Inf. Model.* **2016**, *56*, 1–5, DOI
[`10.1021/acs.jcim.5b00522`](https://doi.org/10.1021/acs.jcim.5b00522). It starts from RDKit ETKDG
embeddings (Riniker, S.; Landrum, G. A. *J. Chem. Inf. Model.* **2015**, *55*, 2562–2574, DOI
[`10.1021/acs.jcim.5b00654`](https://doi.org/10.1021/acs.jcim.5b00654)) and ranks with force
fields: MMFF94 (Halgren, T. A. *J. Comput. Chem.* **1996**, *17*, 490–519, DOI
[`10.1002/(SICI)1096-987X(199604)17:5/6<490::AID-JCC1>3.0.CO;2-P`](https://doi.org/10.1002/%28SICI%291096-987X%28199604%2917%3A5%2F6%3C490%3A%3AAID-JCC1%3E3.0.CO%3B2-P)),
MMFF94s (Halgren, T. A. *J. Comput. Chem.* **1999**, *20*, 720–729, DOI
[`10.1002/(SICI)1096-987X(199905)20:7<720::AID-JCC7>3.0.CO;2-X`](https://doi.org/10.1002/%28SICI%291096-987X%28199905%2920%3A7%3C720%3A%3AAID-JCC7%3E3.0.CO%3B2-X))
and UFF (Rappé, A. K. et al. *J. Am. Chem. Soc.* **1992**, *114*, 10024–10035, DOI
[`10.1021/ja00051a040`](https://doi.org/10.1021/ja00051a040)).

**Force-field energies only choose which conformers openconf keeps. eta never reports them and
never uses them in a result.** Every conformer that survives is optimised again by the level of
theory in your plan, here GFN2-xTB (Bannwarth, C.; Ehlert, S.; Grimme, S. *J. Chem. Theory
Comput.* **2019**, *15*, 1652–1671, DOI
[`10.1021/acs.jctc.8b01176`](https://doi.org/10.1021/acs.jctc.8b01176)).

The example molecule is the Tier 1 diene, (E)-1,3-dimethoxybutadiene. The structure is eta's own
(`tests/e2e/data/structures/RECIPE.md`); the paper stays cited for the name and the chemistry (Liu, F. et
al. *J. Am. Chem. Soc.* **2013**, *135*, 15642–15649, DOI
[`10.1021/ja408437u`](https://doi.org/10.1021/ja408437u)). The script writes two small plans from
the committed Tier 1 GFN2 plan: one on the openconf default with a small `openconf_max_out`, and
one with `sampler: etkdg`, which is v0.9.0's search.

<!-- tutorial-e2e -->
```bash
mkdir -p work
uv run python - <<'EOF'
import json
from pathlib import Path

from eta_rxncat.core import RunPlan
from eta_rxncat.orchestrator.run_plan import load_run_plan

base = load_run_plan("tests/e2e/data/e2e9/t1.gfn2.plan.yaml").model_dump(mode="json")
for name, options in (
    ("diene_openconf", {"seed": 42, "openconf_max_out": 5}),
    ("diene_etkdg", {"seed": 42, "n_embed": 20, "sampler": "etkdg"}),
):
    plan = json.loads(json.dumps(base))
    plan["species"][0]["conformer_options"] = options
    RunPlan.model_validate(plan)
    Path(f"work/{name}.plan.json").write_text(json.dumps(plan))
EOF
uv run eta-rxncat run work/diene_openconf.plan.json --store work/diene_openconf.sqlite --out work/diene_openconf
uv run eta-rxncat run work/diene_etkdg.plan.json --store work/diene_etkdg.sqlite --out work/diene_etkdg
```

Which sampler made each result is part of the record. The summary writes it to `samplers.csv`:

<!-- tutorial-e2e -->
```bash
uv run eta-rxncat summary work/diene_openconf/scheduler_run.json work/diene_etkdg/scheduler_run.json \
  --plan work/diene_openconf.plan.json --plan work/diene_etkdg.plan.json --out work/diene_summary
cat work/diene_summary/samplers.csv
```

`sampler_used` is `openconf`, `etkdg` or `etkdg_fallback`.

### The recorded fallback

If openconf cannot treat an **organic** molecule, eta runs v0.9.0's ETKDG search for it and records
`sampler_used: etkdg_fallback` with the reason in `sampler_fallback_reason`. The reasons are a
closed list: openconf could not sanitise the molecule, returned no conformer, changed the atom
order, or raised an error. In v0.10.0's offline sizing, Tier 5's `TS_proline_O` templates fell back
this way (mission notes, PM5).

A **metal-containing** input never falls back. The node fails with `openconf_failed:<code>` (a TS
node stops with `stopped:openconf_failed:<code>`).

### The diene supplement

openconf's default rule for the central single bond of a diene with a terminal `=CH2`
(`crystalff_205`) allows only 180°, so it returned no s-cis conformer of this diene. The cause was
that rule, not energy: s-cis sits 1.31 kcal/mol above s-trans under MMFF. eta's default
`openconf_torsion_supplement: diene_v1` gives that one rule the angles 180°, +40° and −40°; `none`
uses openconf's own library. In v0.10.0's record (seed 42) openconf gave 8 s-cis of 10 conformers
with the supplement and 0 of 2 without it
(`docs/prd/v0.10.0/ACCEPTANCE_RESULT.json`, `t1_scis_supplement`).

It does **not** cover other conjugated rotors: dienes without a terminal `=CH2`, enones and other
heteroatom conjugation (the enol ether C–O, enamine C–N, acid C–OH and nitrosoarene C–N bonds
among them) or aryl–vinyl bonds. s-cis can still be missed there.

## 2. Frozen atoms

For a TS template, eta computes the atoms that must not move while conformers are sampled:

1. **active**: every forming-bond atom and the template's `constrained_core`;
2. **face_closure**: the atoms that define the face of each forming-bond end;
3. **selectivity**: atoms you declare in `selectivity_atoms` because they control the outcome
   without taking part in bond change.

Here is the set for the proline nitroso-aldol TS `N_Anti_12`. The structure is eta's own; the paper stays
cited for the name and the chemistry (Cheong, P. H.-Y.; Houk, K. N. *J. Am. Chem. Soc.* **2004**, *126*,
13912–13913, DOI [`10.1021/ja0464746`](https://doi.org/10.1021/ja0464746)). No engine runs:

<!-- tutorial-e2e -->
```bash
uv run python - <<'EOF'
from eta_rxncat.orchestrator.run_plan import bind_plan, load_run_plan

bound = bind_plan(load_run_plan("tests/e2e/data/e2e9/t5.gfn2.plan.yaml"))
frozen = bound.ts["TS_proline_N"].templates[0].frozen
for index in frozen.indices:
    print(index, ", ".join(frozen.reasons[index]))
EOF
```

It prints (atom indices are 0-based):

```text
3 active
4 active
6 active
7 active, face_closure
8 active, face_closure
9 face_closure
10 active, face_closure
11 active, face_closure
12 face_closure
```

The plan declares **no** `selectivity_atoms` here. Proline's acid oxygen and hydrogen (atoms 3 and
4), which direct the attack, are already in `N_Anti_12`'s `constrained_core`. Declare only atoms a
source names:

```yaml
ts:
- node_id: TS_example
  templates:
  - template_id: t1
    forming_bonds: [[8, 10]]
    constrained_core: [8, 10]
    selectivity_atoms: [3, 4]
```

Frozen atoms are held while sampling and in the pre-relaxation and graft relaxation. They are
**never** held in the TS search itself (P-RFO), which optimises every atom.

### proline_N as measured

v0.10.0 asked whether openconf finds a second proline_N transition state. It did **not**
(`proline_n_openconf: not_handled`): on GFN2 the seed search failed and there was no openconf
member; on UMA (Wood, B. et al. *Adv. Neural Inf. Process. Syst.* **2025**, *38*, 143528–143564,
DOI [`10.52202/085713-4310`](https://doi.org/10.52202/085713-4310)) the one openconf sample
converged onto the seed's own saddle and merged with it. The proline O/N free-energy gap is not
computable on either engine, because no `TS_proline_O` template located a transition state.

## 3. A metal complex

A metal complex usually has no usable SMILES. Bind it with `identity: perceived_graph`: its bond
graph is read from the first seed geometry (covalent radii), and openconf searches from that seed.
`sampler: etkdg` is refused for such a species. The example is a small copper(I) complex:

<!-- tutorial-e2e -->
```bash
uv run python - <<'EOF'
import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

from eta_rxncat.core import RunPlan
from eta_rxncat.orchestrator.run_plan import load_run_plan

mol = Chem.AddHs(Chem.MolFromSmiles("[Cu](Cl)<-n1ccccc1"))
AllChem.EmbedMolecule(mol, randomSeed=11)
seed = {
    "symbols": [atom.GetSymbol() for atom in mol.GetAtoms()],
    "coordinates": mol.GetConformer().GetPositions().round(4).tolist(),
    "charge": 0,
    "spin_multiplicity": 1,
}
plan = load_run_plan("tests/e2e/data/e2e9/t1.gfn2.plan.yaml").model_dump(mode="json")
node = plan["graph"]["nodes"][0]
node["id"] = node["label"] = "cu_pyridine"
node["templates"][0]["components"][0].update(state=seed, label="cu_pyridine")
plan["species"] = [
    {
        "node_id": "cu_pyridine",
        "template_id": node["templates"][0]["id"],
        "component_index": 0,
        "identity": "perceived_graph",
        "seed_geometries": [seed],
        "conformer_options": {"seed": 42, "openconf_max_out": 3},
    }
]
plan["topology_policy"] = "report"
RunPlan.model_validate(plan)
Path("work/cu_pyridine.plan.json").write_text(json.dumps(plan))
EOF
uv run eta-rxncat run work/cu_pyridine.plan.json --store work/cu_pyridine.sqlite --out work/cu_pyridine
```

For metal species the topology check records changes and does not drop members
(`topology_policy: report`).

## 4. The copper transition state

`tests/e2e/data/openconf_cu/` holds a 95-atom copper hydrocupration TS taken from openconf's Rowan
example. **No paper stands behind it** (`SOURCES.md`); it is a reproducibility example, not a
comparison with literature. Its plan names the forming bonds H79–C81 and Cu78–C80. For metal TS
searches use openconf's `transition_metal` preset: the TS default preset, `rapid`, gives no sample
for this structure.

The run takes several minutes on GFN2:

<!-- tutorial-e2e -->
```bash
uv run eta-rxncat run tests/e2e/data/openconf_cu/cu_ts.gfn2.plan.yaml \
  --store work/cu_ts.sqlite --out work/cu_ts
```

In v0.10.0's record the GFN2 run located the TS with one imaginary mode (−1316 cm⁻¹). Its only
member is the seed: with `openconf_max_out: 1` the one openconf sample duplicated the seed
(`ACCEPTANCE_RESULT.json`, `cu_ts.gfn2`).

### The copper minimum (UMA only; not run by the tutorial E2E)

From a located UMA TS, eta's recipe displaces the structure along the imaginary mode toward the
reactant, minimises it, checks it and searches its conformers:

<!-- tutorial-not-run: UMA -->
```bash
uv run eta-rxncat run tests/e2e/data/openconf_cu/cu_ts.uma.plan.yaml \
  --store work/cu_ts.uma.sqlite --out work/cu_ts.uma
uv run python tests/e2e/cu_minimum.py --record work/cu_ts.uma/scheduler_run.json \
  --store work/cu_ts.uma.sqlite --out work/cu_min
uv run eta-rxncat run tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml \
  --store work/cu_min.sqlite --out work/cu_min.run
```

The second command rewrites `tests/e2e/data/openconf_cu/cu_min.uma.plan.yaml`.

Recorded result (v0.10.0, slice 09, which reran slice 05's UMA TS after the H–C window was added;
`ACCEPTANCE_RESULT.json`, `cu_min`): the recipe passed; the minimum has no imaginary mode and lost
or gained no bond; H79–C81 went from 1.579 Å at the TS to 2.667 Å in the minimum; openconf's
search gave 6 conformers.

## 5. CREST for transition states (opt-in)

[CREST](https://github.com/crest-lab/crest) can sample TS conformers instead of openconf. It is
off unless a plan says `sampler: crest`; minima always use openconf or ETKDG.

Cite CREST 3.0.2 (commit `af7eb99`, LGPL-3.0-or-later) as Pracht, P.; Grimme, S.; Bannwarth, C.;
Bohle, F.; Ehlert, S.; Feldmann, G.; Gorges, J.; Müller, M.; Neudecker, T.; Plett, C.; Spicher, S.;
Steinbach, P.; Wesołowski, P. A.; Zeller, F. *J. Chem. Phys.* **2024**, *160*, 114110, DOI
[`10.1063/5.0197592`](https://doi.org/10.1063/5.0197592), and its search method as Pracht, P.;
Bohle, F.; Grimme, S. *Phys. Chem. Chem. Phys.* **2020**, *22*, 7169–7192, DOI
[`10.1039/C9CP06869D`](https://doi.org/10.1039/C9CP06869D).

### Provisioning

eta does not install or ship CREST. Download `crest-gnu-12-ubuntu-latest.tar.xz` from the CREST
v3.0.2 release, check it and extract it:

<!-- tutorial-not-run: downloads and installs CREST -->
```bash
echo "8e5bd18b06f99741ebd7bb71b3a996295f391b2f076aaeab739740f709e9554d  crest-gnu-12-ubuntu-latest.tar.xz" | sha256sum -c
mkdir -p ~/.local/share/eta-rxncat/crest/3.0.2
tar -xJf crest-gnu-12-ubuntu-latest.tar.xz -C ~/.local/share/eta-rxncat/crest/3.0.2
export ETA_RXNCAT_CREST=~/.local/share/eta-rxncat/crest/3.0.2/crest/crest
```

The binary is found through the `binary=` argument, then `ETA_RXNCAT_CREST`, then `PATH`. Any
version other than 3.0.2 is refused before a run starts.

### Using it

```yaml
ensemble_options:
  sampler: crest
  crest_method: gfnff    # the default; gfn2 is the other choice
```

`gfnff` is GFN-FF (Spicher, S.; Grimme, S. *Angew. Chem. Int. Ed.* **2020**, *59*, 15665–15673, DOI
[`10.1002/anie.202004239`](https://doi.org/10.1002/anie.202004239)); `gfn2` is GFN2-xTB (cited
above).

Three runtime settings control the CREST process. They are recorded but are **not** part of any
cache key, because they do not define the result:

| Variable | Meaning | Default |
|---|---|---|
| `ETA_RXNCAT_CREST_THREADS` | threads | 8 |
| `ETA_RXNCAT_CREST_TIMEOUT_S` | timeout, seconds | 1800 |
| `ETA_RXNCAT_CREST_MEMORY_MAX_MB` | memory cap, MB | none |

**Why there is a cache.** CREST's search is stochastic: two runs on the same input can return
different conformer sets. eta stores the raw CREST output in the run's store and replays it, so a
run you resume or audit sees the same conformers.

**The freeze is approximate.** CREST holds the frozen atoms with constraints, so they drift, and it
may rotate the molecule. eta therefore superposes every conformer on the frozen atoms of the seed,
resets those atoms to the seed exactly, and then checks the bonds and clashes of each start.
Excluded starts are counted. A failed CREST search stops the node; there is no fallback to openconf
or ETKDG.

### What v0.10.0 measured (UMA only; not run by the tutorial E2E)

Recorded in `ACCEPTANCE_RESULT.json` (`crest_t5_uma`, `crest_cu_ts_uma`), with `crest_method:
gfnff`:

| TS node | raw CREST conformers | starts searched | outcome beside openconf |
|---|---|---|---|
| `TS_proline_N` | 34 | 5 | same one member |
| `TS_dma_O` | 162 | 9 | same one member |
| `TS_dma_N` | 208 | 10 | same one member |
| `TS_dma_N14` | 165 | 10 | same one member |
| `TS_proline_O` | — | 0 | the seed search fails, as with openconf |
| Cu TS | 177 | 4 | three members, one of them new |

On the copper TS, one CREST member is 2.85 kcal/mol below the seed in quasi-RRHO free energy
(Grimme 2012, above); openconf's best was 2.45 kcal/mol below it. The Cu plan defines no reactants,
so there is no ΔG‡. Starts beyond `max_research` are not searched.

**The loose pucker.** A diagnostic froze only the forming-bond atoms and the face closure of
proline_N, which lets the pyrrolidine ring pucker. CREST then found the other pucker, but the one
search from it relaxed back to the seed's pucker before P-RFO and located the seed TS again
(`crest_loose_pucker_diagnostic`). No other-pucker transition state was found from that start. The
project keeps its frozen-atom definition (forming bonds, constrained core and face closure).

The command is the same `eta-rxncat run` with a plan that says `sampler: crest`, for example:

<!-- tutorial-not-run: UMA and CREST -->
```bash
uv run eta-rxncat run tests/e2e/data/openconf_cu/cu_ts.crest.uma.plan.yaml \
  --store work/cu_ts.crest.sqlite --out work/cu_ts.crest
```
