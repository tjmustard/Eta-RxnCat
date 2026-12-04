# v0.10.0 discrepancy register

**Purpose.** This register records the differences between what v0.10.0 planned and what the
earlier plan documents say. v0.10.0 has no PRD zip, so there is no starter implementation. The
rows are those of mission `missions/release-0.10.0/SPEC.md` §5 "Discrepancies"; R- and T-numbers
cite that SPEC.

**Status.** `open` means the row is logged and no audit has yet named it as satisfied. `resolved`
names the slice that settled it.

| Id | Item | Resolution | Status |
|---|---|---|---|
| DV-01 | No PRD zip for v0.10.0 (TJ inserted the release) | Recorded; nothing to unpack. The release's design documents are exported to `docs/prd/v0.10.0/design/` by slice 07 | resolved (slice 07) |
| DV-02 | EnumerationPlan templates have no `selectivity_atoms` field | Follow-on, not in v0.10.0: slice 03 applies frozen-atom parts 1 and 2 (active and face closure) to those templates (R3) | resolved as a follow-on (slice 03) |
| DV-03 | v0.10.3 draft: GW-1 seeds-only | Changed in v0.10.0: slice 04's `identity: perceived_graph` species are searched by openconf from at least one seed (R11) | resolved (slice 04) |
| DV-04 | v0.7.0/v0.8.0 E2E fixtures under the larger frozen set | Not rerun (T8); listed for TJ | resolved: not rerun (slice 07) |
| DV-05 | Pinned-bounds ETKDG (R17's old "not handled" branch; the v0.10.2 slot) | Dropped by TJ CREST Q6 A (replan 6), from v0.10.0 and the v0.10.2 slot; recorded by slice 07 (R33) | resolved: dropped (slice 07) |
