## Context

ADR-0041 (CANON) allows a narrow exception to ADR-0016: `cartesian_basis` is keyed only when True, which is safe because "an absent key means spherical, permanently". v0.10.0 adds sampler keys whose default is new, and whose absent value therefore **changes meaning** (red team H-C): an absent `sampler` meant ETKDG in v0.9.0 and means openconf in v0.10.0.

## Decision

- Every new sampler/openconf key on `ConformerOptions` and `TSEnsembleOptions` is omitted from plan and record dumps at its default, so every committed plan keeps its `plan_sha256`. This **widens ADR-0041's exception** to these keys, stated here explicitly.
- Because the absent key's meaning changed, `plan_sha256` does **not** identify the sampler across eta versions. Records therefore state what ran: `sampler_used ∈ {etkdg, openconf, etkdg_fallback}` plus `sampler_fallback_reason`, set on every new conformer set and TS ensemble result; a record without it is read as legacy `etkdg`.
- `sampler` never enters stage options. The ETKDG path's stage options are v0.9.0's byte for byte; the openconf path adds its effective `openconf_*` values and `openconf_version`, so the two paths never share a cache key.
- A unit test re-dumps every committed plan and fixture and asserts byte equality.

Proposed by resolve at the v0.10.0 compile; TJ approves with `/hyper-lore-approve`.
