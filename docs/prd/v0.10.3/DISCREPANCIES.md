# v0.10.3 discrepancy register

The differences between the draft or compiled plan for v0.10.3 and the code, the data or the runs,
from mission `missions/release-0.10.3/SPEC.md`, its `NOTES.md` and the slice records. R- and
M-numbers cite that SPEC.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. `resolved`
names the audited slice that settled it. An audit lists a row in its PASS handoff when its slice
satisfies it, and the scribe closes it at v0.10.3 docs time.

| Id | Draft or plan | Real code or data | Resolution | Slice | Status |
|---|---|---|---|---|---|
| DV-01 | K2 window [14.9, 19.5] (a margin of 1.0) | The released tool widens by 1.5 and rounds outward (R-1) | K2 is [14.4, 20.0]; TJ approved it at Phase 3 | 03, 04 | resolved (slices 03, 04) |
| DV-02 | Every structure of a gate basis has a converged second measurement | `TS_cis` had none: its pre-run search ended at the step limit (R-2) | A default-off sign basis from the first measurement, and an electronic-energy basis, test-side | 03 | resolved (slice 03) |
| DV-03 | The sign basis from one measurement is asked for | The tool takes it automatically for a sign entry with no converged second measurement | Recorded; a window entry still refuses | 03 | resolved (slice 03) |
| DV-04 | A new graph-node field keeps every committed pin | Two fresh-run snapshot tests compare key for key | The two tests check E, then compare; pins and snapshots unchanged | 01 | resolved (slice 01) |
| DV-05 | A per-TS threshold is a plan and validator change | The review export, refinement and the fallback path also judge a TS | Changed in all of them, byte-neutral at the default | 02 | resolved (slice 02) |
| DV-06 | The records and the case use one id for the minimum | The measurement records say `4atrans`, the case `int4atrans` | A default-off `--alias` option | 03 | resolved (slice 03) |
| DV-07 | The GFN2 transition-state rows read `missing` | Both `missing` (`max_steps`, `mode_lost`); TJ confirmed the GFN2 rows as failed, an unwanted hydrogen transfer | Report-only; stated as expected against actual | 04, 05 | resolved (slice 04) |
| DV-08 | The planned distances and stop rules describe each TS's motion | Relaxed UMA `TS_cis` gains three Ru contacts to the N-aryl ring; no stop rule covers it | TJ confirmed `TS_cis` with the contacts shown; recorded, not gated; the structure-identity gate is planned for v0.10.4 | 04, 05 | open (follow-on) |
| DV-09 | The values describe the reaction's barriers | One conformer per structure (TJ, 2026-12-05) | Labelled in the case text, tutorial, CHANGELOG and README; ensembles planned for v0.10.4 | 05 | open |
| DV-10 | The header comment of `case.yaml` says every row is unconfirmed | The rows record `status: confirmed` | Not changed: the file's sha256 is recorded in the release record and the promoted comparisons | none | open (follow-on) |
| DV-11 | Slice 05: the Roadmap renumbers no Planned line | A release for structure identity and conformer ensembles was added as v0.10.4 | Later lines renumbered (v0.10.5 charged to v0.10.10 Rh) under TJ's "renumber or shift as you need" | 05 | open |
| DV-12 | Records written before the renumbering name the point releases by their old numbers | ADR-0094 builds the Pd item in v0.10.6 (now v0.10.7); `docs/case-studies/POLICY.md` says "v0.10.2 to v0.10.6"; the mission SPEC puts `breaking_bonds` at "v0.10.4+" and the metal bond rule at v0.10.4 (now v0.10.5) | Not changed (outside the slice's touches); read them against the README Roadmap | none | open (follow-on) |
