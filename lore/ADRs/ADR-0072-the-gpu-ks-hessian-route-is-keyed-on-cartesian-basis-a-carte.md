## Context

The PySCF engine routes a GPU KS Hessian to the analytic path only for classes in its support record
(ADR-0018 family; the v0.2.0 record, limit 1e-4 Eh/Bohr², grid response on). The class ignored
`cartesian_basis` (ADR-0041), so a Cartesian-d stage could take a route measured only with spherical
functions (v0.7.1 known issue). Resolve measured (v0.8.0 PM4 step 6) M06-2X/6-31G(d) Cartesian d,
class RKS / no solvent / no ECP / grids 3: analytic vs FD of grid-response gradients max |ΔH| =
1.21e-4, ν_imag agreeing to 0.46 cm⁻¹; eta's own FD path, without grid response, is 2.5e-3 off.

## Decision

- The routing class carries `cartesian_basis`. Every existing class is a `cartesian_basis = false`
  class, so those routes are unchanged.
- A Cartesian-d stage is analytic only for a recorded Cartesian-d class; otherwise it uses FD of GPU
  analytic gradients.
- A record row may carry its own limit, approved by TJ; the default stays 1e-4. The measured M06-2X
  Cartesian-d class is recorded at 1.21e-4 under a 2e-4 limit, subject to TJ's answer on row
  `qitem-20261129020245-e7ee95b660331544`.
- Routing stays a runtime choice recorded in `hessian_method`; no stage key changes.

## Consequences

- The v0.8.0 DFT TS refinement uses a measured route.
- eta's FD Hessian still takes gradients without grid response: a stated known issue.
- Refines ADR-0041 and the ADR-0018 support record.
