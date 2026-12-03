## Context

ADR-0043 (CANON) makes per-fragment ETKDGv3 plus seeded Cartesian perturbations the TS conformer sampler. TJ v0.10.0 Q-O2 "B: Default now" makes openconf the default; TJ Q-T2 B: "openconf samples only", no seeded perturbations beside them, accepting that ensembles shrink to 1–5 members per template (red team measured 1–2 on Tier 3/5 templates; up to 5 with `rapid`).

## Decision

- `TSEnsembleOptions.sampler` defaults to `"openconf"` (plan-wide through `ensemble_options`). The openconf path builds one molecule of the whole seed (perceived graph without forming bonds; per-ligand bond orders for metal fragments) and runs openconf's frozen-pose search holding the frozen atoms. Samples are `openconf:<k>`.
- No perturbations and no ETKDG embeds on the openconf path. `n_embed`, `n_perturb` and `perturb_sigma_angstrom` stay in the options and dumps and drive only `sampler: etkdg` (v0.9.0 exactly) and the organic fallback.
- Determinism: seed ≥ 1, one thread, process-global RNG saved and restored around each call. Sampling stays uncached; everything after sampling (frozen-atom reset, pre-dedup, cached pre-relaxation, P-RFO, gates, face check ADR-0042, merge ADR-0044) is unchanged.
- The TS default preset is chosen by measurement on proline_N (v0.10.0 slice 03, PM1).
- Amends ADR-0043.

## Consequences

Every TS ensemble and Boltzmann-weighted selectivity changes from v0.9.0; the changes go to TJ as Phase 3 deltas.

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
