# Synthetic case data

Data-only cases for the `eta_rxncat.casestudy` tests. Every number here is invented to exercise
the models, formulas, codes and selectors; none is a literature value. `formulas/` covers every
formula and selector, `minimal/` is the smallest case. The plan files are copies of our v0.10.7
plans `tests/fixtures/v0.10.7/t4.gfn2/runs/pruned/plan.json` and
`tests/fixtures/v0.10.7/t4.uma/runs/pruned/plan.json`, written with indent 1 and sorted keys (the UMA
one with a GFN2 single-point refinement added).
`pm_synthetic/` holds invented precompute records (`MANIFEST.json`, `result.json`, geometries) for
`tests/e2e/derive_case_pm.py`: two reactants and two transition states.

### References

- Grimme, S. *Chem. Eur. J.* **2012**, *18*, 9955-9964. DOI:
  [`10.1002/chem.201200497`](https://doi.org/10.1002/chem.201200497). Used for: the one DOI the
  synthetic cases cite.
