# v0.10.0 discrepancy register

**Purpose.** This register records the differences between what v0.10.0 planned and what the
earlier plan documents say. v0.10.0 has no PRD zip, so there is no starter implementation. The
rows are those of mission `missions/release-0.10.0/SPEC.md` §5 "Discrepancies"; R- and T-numbers
cite that SPEC.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied.

| Id | Item | Resolution | Status |
|---|---|---|---|
| DV-01 | No PRD zip for v0.10.0 (TJ inserted the release) | Recorded; nothing to unpack | open |
| DV-02 | EnumerationPlan templates have no `selectivity_atoms` field | Follow-on; parts 1+2 applied (R3) | open |
| DV-03 | v0.10.3 draft: GW-1 seeds-only | Changed here: `perceived_graph` searched by openconf from ≥ 1 seed (R11) | open |
| DV-04 | v0.7.0/v0.8.0 E2E fixtures under the larger frozen set | Not rerun (T8); listed for TJ | open |
