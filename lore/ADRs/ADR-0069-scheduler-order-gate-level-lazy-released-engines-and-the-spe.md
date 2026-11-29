## Context

v0.8.0's scheduler must order tasks, gate pathways (ADR-0046), fall back across ranked templates
(ADR-0050 for TS seeds; ADR-0004 ranks), and share one process between engines on an 8 GB card
(ADR-0008).

## Decision

- **Serial, deterministic order.** Phase A: tiers ascending, opt levels, nodes by id, templates by
  rank only while falling through. Typed rules are evaluated once after their tier at the gate level
  (default the last opt level; a refinement gate level moves that refinement into Phase A). A
  pathway with no valid member prunes nothing (`no_valid_member:<p>`). Phase B: refinement levels on
  computed, unpruned nodes. Phase C: cycles. Untyped rules stay inert and are listed.
- **TS fallback** keeps the v0.7.0 allow-list (`falls_through`) unchanged.
- **Species fallback** uses one table classifying every drop reason as a template fault, benign or
  a host/engine fault; it falls through only on an empty ensemble whose non-benign reasons are all
  template faults; anything else stops the node; `EngineError` propagates.
- **Engine lifecycle.** One engine per level group, built at the group's first cache miss and
  released before the next (close, drop references, gc, torch cache, CuPy pools).

## Consequences

- The same plan gives the same task list; an all-hit rerun constructs no engine.
- A new species drop reason fails a test until it is classified.
- Refines ADR-0046 and ADR-0050 without changing them.
