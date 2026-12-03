## Context

TJ, v0.10.0 Q-R2 (verbatim): "Fallback tip ETKDG for organic molecules now and in the future fall back to crest for all molecules". The lead relayed: the fallback is recorded, never silent (sampler used and reason on the summary and the review page), and a metal-containing species fails with a clear error. CREST/xtb are LGPL, so CREST would run as an external subprocess, never vendored.

## Decision

- Fallback triggers are a closed list: `openconf_sanitize_failed`, `openconf_no_conformers`, `openconf_atom_order_changed`, `openconf_ligand_bond_orders_failed`, `openconf_error:<Class>`. `openconf_version_mismatch` (an install fault) and plan-validation codes never trigger it.
- An **organic** input (no atom with Z in 21–30, 39–48, 57–80, 89–112) falls back automatically to v0.9.0's ETKDG path with the same options, for minima and for TS ensembles, recorded as `sampler_used: etkdg_fallback` plus the reason.
- A **metal-containing** input never falls back: a species node fails `openconf_failed:<code>`, and a TS node stops `stopped:openconf_failed:<code>`.
- ADR-0050's allow-list is unchanged: openconf faults are not template faults, so a metal TS stops rather than falling through.
- Reading "organic molecules" as covering TS ensembles too is resolve's mediation (red team M-c's recommendation); the lead may route a different reading to TJ.
- Future: CREST becomes the fallback for all molecules (openconf, then ETKDG for organic inputs, then CREST) in its own later release with its own ADR. v0.10.0 only adds the roadmap line.

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
